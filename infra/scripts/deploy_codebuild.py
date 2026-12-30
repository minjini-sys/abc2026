#!/usr/bin/env python3
"""CodeBuild 경유 배포 스크립트.

로컬 Docker가 안 되는 환경(예: 이 프로젝트 개발 PC)에서 쓰는 배포 경로다. 로컬에서
직접 `docker build`가 가능하면 대신 deploy.sh / deploy.ps1을 쓰면 된다 — 그 스크립트는
로컬 이미지를 바로 ECR에 푸시하고, 이 스크립트는 소스 zip을 만들어 CodeBuild에 넘기고
CodeBuild가 원격에서 빌드+푸시+`ecs update-service --force-new-deployment`까지 한다.

전제:
  - infra/에서 terraform apply가 이미 한 번 성공해서 CodeBuild 프로젝트·S3 버킷·ECS
    클러스터/서비스가 이미 존재한다 (infra/codebuild.tf 참고).
  - AWS CLI에 자격증명이 설정돼 있다 (aws configure), infra/terraform.tfvars의 리전과 일치.
  - 저장소 루트에서 실행: python infra/scripts/deploy_codebuild.py

동작:
  1. 저장소를 zip으로 묶는다 (.env, .git, node_modules, .venv 등 제외 — .env가 zip에
     들어가면 절대 안 된다, 예전에 실수로 포함된 zip을 S3에 올렸다가 바로 지운 사고가 있었음).
  2. zip을 S3 소스 버킷에 업로드한다.
  3. CodeBuild 빌드를 트리거하고, 끝날 때까지 상태를 폴링한다.
  4. 완료 후 로컬 zip을 정리한다.

주의: CodeBuild가 이미지 빌드+푸시 후 서비스를 강제 재배포하지만, ECS 서비스의
desired_count가 0이면 태스크가 0개인 채로 남는다 — 배포 후 실제로 반영을 확인하려면
desired_count를 1로 올려야 한다 (HANDOFF.md 5절 또는 이 디렉터리의 restart_services.sh
참고).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

EXCLUDE_DIRS = {".git", ".venv", "node_modules", ".terraform", "__pycache__", ".next", "_보관", ".claude"}
EXCLUDE_FILES = {".env", "로그.md"}

DEFAULT_PROJECT_NAME = "aiquantmaker-deploy"
DEFAULT_SOURCE_BUCKET = "aiquantmaker-build-src-20260804005423647500000001"
DEFAULT_REGION = "ap-northeast-2"


def build_source_zip(out_path: Path) -> int:
    if out_path.exists():
        out_path.unlink()
    n = 0
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(REPO_ROOT):
            dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
            for fn in filenames:
                if fn in EXCLUDE_FILES:
                    continue
                full = Path(dirpath) / fn
                rel = full.relative_to(REPO_ROOT).as_posix()
                if rel == "infra/source.zip":
                    continue
                zf.write(full, rel)
                n += 1
    return n


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=True, **kwargs)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-name", default=os.environ.get("CODEBUILD_PROJECT", DEFAULT_PROJECT_NAME))
    ap.add_argument("--source-bucket", default=os.environ.get("SOURCE_BUCKET", DEFAULT_SOURCE_BUCKET))
    ap.add_argument("--region", default=os.environ.get("AWS_REGION", DEFAULT_REGION))
    ap.add_argument("--no-wait", action="store_true", help="빌드 트리거만 하고 상태 폴링은 안 함")
    args = ap.parse_args()

    zip_path = REPO_ROOT / "infra" / "source.zip"

    print("== 1/4 소스 zip 생성 ==")
    n_files = build_source_zip(zip_path)
    assert ".env" not in {p for p in zipfile.ZipFile(zip_path).namelist()}
    print(f"done: {n_files} files -> {zip_path}")

    print("== 2/4 S3 업로드 ==")
    run(["aws", "s3", "cp", str(zip_path), f"s3://{args.source_bucket}/source.zip", "--region", args.region])

    print("== 3/4 CodeBuild 트리거 ==")
    result = run(
        [
            "aws", "codebuild", "start-build",
            "--project-name", args.project_name,
            "--region", args.region,
            "--query", "build.id",
            "--output", "text",
        ],
        capture_output=True, text=True,
    )
    build_id = result.stdout.strip()
    print(f"build id: {build_id}")

    if args.no_wait:
        print("--no-wait 지정됨 — 폴링 생략. 상태 확인:")
        print(f"  aws codebuild batch-get-builds --ids {build_id} --region {args.region} "
              f"--query 'builds[0].{{status:buildStatus,phase:currentPhase}}' --output table")
    else:
        print("== 4/4 빌드 상태 폴링 (SUCCEEDED/FAILED까지) ==")
        terminal = {"SUCCEEDED", "FAILED", "FAULT", "STOPPED", "TIMED_OUT"}
        while True:
            r = run(
                [
                    "aws", "codebuild", "batch-get-builds",
                    "--ids", build_id, "--region", args.region,
                    "--query", "builds[0].buildStatus", "--output", "text",
                ],
                capture_output=True, text=True,
            )
            status = r.stdout.strip()
            print(f"  status: {status}")
            if status in terminal:
                if status != "SUCCEEDED":
                    print(f"빌드 실패: {status}", file=sys.stderr)
                    return 1
                break
            time.sleep(15)

    print("== 정리 ==")
    if zip_path.exists():
        zip_path.unlink()
        print(f"removed {zip_path}")

    print(
        "\n완료. desired_count가 0인 서비스는 이 배포로 자동 반영되지 않는다 — "
        "restart_services.sh (또는 HANDOFF.md 5절 명령)으로 desired_count를 올린 뒤 확인할 것."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
