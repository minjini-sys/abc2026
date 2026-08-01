# -*- coding: utf-8 -*-
"""Build word/document.xml body content for the AI Quant Maker paper,
inserted into the official ABC Camp paper-template.docx structure.
Run from paper/template/ with the unpacked/ directory present.
"""
import re
from xml.sax.saxutils import escape

UNPACKED = "unpacked"

def esc(s):
    return escape(s)

def p(style, text, jc=None, extra=""):
    """One paragraph, single run, given pStyle."""
    ppr = f'<w:pStyle w:val="{style}"/>'
    if jc:
        ppr += f'<w:jc w:val="{jc}"/>'
    ppr += extra
    if text == "":
        return f'<w:p><w:pPr>{ppr}</w:pPr></w:p>'
    return f'<w:p><w:pPr>{ppr}</w:pPr><w:r><w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'

def empty(style="a3"):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr></w:p>'

paras = []

# ---- Korean title (a4), 3 lines ----
paras.append(p("a4", "자연어 인터뷰와 검증 게이트를 결합한"))
paras.append(p("a4", "포용적 퀀트 투자 가설 생성 시스템:"))
paras.append(p("a4", "AI 퀀트 메이커"))
paras.append(empty())
paras.append(empty())

# ---- Korean author block (a3, matching sample convention) ----
paras.append(p("a3", "김민진*"))
paras.append(p("a3", "*한신대학교 AISW학과"))
paras.append(p("a3", "[이메일 입력]"))
paras.append(empty())
paras.append(empty())
paras.append(empty())

# ---- English title (a9) ----
paras.append(p("a9", "A Natural-Language Interview and Verification-Gated System for"))
paras.append(p("a9", "Inclusive Quantitative Investment Hypothesis Generation: AI Quant Maker"))
paras.append(empty())
paras.append(empty())

# ---- English author (aa) + affiliation (a3) ----
paras.append(p("aa", "Min-Jin Kim"))
paras.append(p("a3", "*Department of Computing and Artificial Intelligence, Hanshin University", jc="center"))
paras.append(empty())
paras.append(empty())

# ---- Abstract ----
paras.append(p("a3", "요   약", jc="center"))
abstract = ("본 연구는 퀀트 투자 지식이 없는 사용자가 자연어 인터뷰만으로 투자 가설을 생성하고, 이를 검증 가능한 퀀트 조건식으로 변환해 "
    "백테스트 결과와 위험 설명을 받을 수 있는 시스템 “AI 퀀트 메이커”를 제안한다. 생성형 AI가 만든 조건식은 팩터 화이트리스트와 "
    "스키마 기반 검증 게이트를 통과한 것만 백테스트 엔진에 전달되며, 외부 API 실패 시에도 규칙 기반 폴백으로 서비스가 지속되도록 설계했다. "
    "기능 검증 결과 화이트리스트에 없는 팩터를 포함한 가설은 차단되고 정상 가설만 통과함을 확인했다. 현재 평가는 합성 데이터와 제한적 "
    "실데이터, 스모크 테스트에 한정되며, 실제 사용자의 이해도·위험 인지 개선 효과는 향후 검증이 필요하다.")
paras.append(p("ab", abstract))
paras.append(empty())
paras.append(empty())

# ---- 1. 서론 ----
paras.append(p("1", "1. 서 론"))
paras.append(p("a3",
    "퀀트 투자는 전통적으로 코딩, 금융공학, 데이터 처리 역량을 모두 요구해 왔다. 인텔리퀀트와 젠포트 같은 국내 노코드 퀀트 플랫폼은 "
    "블록 조립형 UI[1]나 문답형 프리셋 선택[2]을 통해 코딩 장벽을 낮췄다. 그러나 두 서비스 모두 “무엇을 조합해야 하는가”에 "
    "대한 개념적 판단은 여전히 사용자에게 남겨둔다 — 어떤 팩터를 선택하고 어떤 방향과 가중치로 조합할지는 결국 사용자의 퀀트 지식에 "
    "의존한다. 노코드/로우코드 플랫폼 일반에 대한 연구도 이러한 도구가 코딩 장벽은 낮추지만 도구를 다루는 역량 자체는 여전히 요구한다는 "
    "점을 지적한다[3]. 한편 최근 자연어 인터페이스에 대한 사용자 연구는, 자연어 인터페이스의 가치가 전문가 대비 절대적 우월성에 있는 것이 "
    "아니라 해당 도구에 능숙하지 않은 사용자의 진입장벽을 낮추는 데 있음을 시사한다[4]. 본 연구는 이 지점 — 조합 능력이 아니라 "
    "“무엇을 조합할지”에 대한 개념 이해 장벽 — 을 자연어 인터뷰와 생성형 AI로 완화하는 것을 목표로 한다."))
paras.append(p("a3", "본 연구의 질문은 다음과 같다."))
paras.append(p("a3", "RQ1. 자연어 기반 인터뷰가 초보자의 투자 목표를 실행 가능한 퀀트 전략(팩터 조건식)으로 변환할 수 있는가?"))
paras.append(p("a3", "RQ2. 팩터 화이트리스트와 스키마 검증이 생성형 AI의 잘못된 전략 출력을 통제할 수 있는가?"))
paras.append(p("a3", "RQ3. 백테스트 결과의 자연어 설명이 초보자의 위험 이해를 지원할 수 있는가?"))
paras.append(p("a3",
    "본 연구의 기여는 다음 네 가지다. 첫째, 사용자가 조건식을 직접 조합하지 않고 5문항 자연어 인터뷰만으로 투자 가설을 얻는 구조를 "
    "구현했다. 둘째, 생성형 AI의 출력을 곧바로 실행하지 않고 팩터 화이트리스트·스키마 검증 게이트를 통과한 것만 백테스트로 전달하는 "
    "안전장치를 두었다. 셋째, 외부 API 실패 시 규칙 기반 폴백으로 서비스 연속성을 확보했다. 넷째, 백테스트의 수치 결과를 초보자용 자연어 "
    "설명으로 변환하는 구조를 두었다. RQ1, RQ2는 현재 구현과 기능 검증으로 답할 수 있으나, RQ3는 사용자 실험을 수행하지 않았으므로 설계 "
    "목표로만 제시하고 향후 과제로 남긴다."))
paras.append(empty())

# ---- 2. 관련 연구 ----
paras.append(p("1", "2. 관련 연구 및 기존 서비스의 한계"))
paras.append(p("a3",
    "Shneiderman[5]은 인간 중심 AI(Human-Centered AI) 프레임워크에서, 시스템의 자동화 수준과 인간의 통제 수준을 동시에 높일 때 "
    "신뢰할 수 있고 안전한 AI 시스템에 도달할 수 있다고 주장한다. 생성형 AI 출력에 대한 가드레일 연구[6]는 할루시네이션·강건성 등 다양한 "
    "기준에 대해 출력 이후 검증(post-hoc validation)이 실무적으로 널리 쓰이는 접근임을 정리한다. 금융 도메인에서는 설명가능 AI(XAI)에 "
    "대한 규제 요구가 일반 도메인보다 엄격하며, 로보어드바이저형 시스템의 설명이 실제로 금융 규제의 설명 요구사항을 충족하는지를 검토한 "
    "연구도 존재한다[7]. 설명가능 AI 연구를 접근성 관점에서 조사한 서베이[8]는 XAI 연구가 전문가가 아닌 다양한 배경의 사용자를 실제로 "
    "고려했는지를 체계적으로 점검할 필요가 있음을 보인다. 알고리즘 트레이딩 분야에서는 머신러닝 모델을 이용한 투자 전략 생성 연구가 다수 "
    "존재하며[9], 이는 학습된 모델 기반 접근과 본 연구처럼 사전 정의된 팩터를 규칙적으로 조합하는 접근을 구분하는 배경이 된다."))
paras.append(p("a3",
    "국내 노코드 퀀트 서비스와의 비교를 위해 공식 홈페이지를 조사했다. 인텔리퀀트는 iQ Studio에서 사용자가 직접 블록을 조립해 "
    "알고리즘을 구성하고, iQ Live를 통해 나무증권과 연동한 자동매매를 지원한다[1]. 퀀터스는 100개 이상의 투자 지표를 사용자가 직접 "
    "설정하는 방식으로 백테스트를 지원하며 DB증권과의 연동을 추진 중이다[10]. 젠포트는 투자금·보유기간 등에 답하는 30초 문답형 UI로 "
    "사전 정의된 전략 카테고리 중에서 선택하게 하며, 다수 증권사와 연동한 예약매매를 지원한다[2]. 세 서비스 모두 백테스트와 자동매매 "
    "연동을 제공한다는 공통점이 있으나, 사용자의 자연어 답변으로부터 AI가 새로운 조건식을 생성해 주는 기능은 공식 자료에서 확인되지 "
    "않았다. 또한 세 서비스 모두 AI가 생성한 전략 출력에 대한 사후 검증 절차, 그리고 외부 장애 시의 폴백 동작을 공개하지 않아 이 항목들은 "
    "본 연구에서 비교 불가로 남겨두었다."))
paras.append(empty())

# ---- 3. 제안 시스템 ----
paras.append(p("1", "3. 제안 시스템: AI 퀀트 메이커"))
paras.append(p("1", "3.1 전체 파이프라인"))
paras.append(p("a3",
    "시스템은 다음 순서로 동작한다: 사용자 자연어 입력(5문항 인터뷰) → 투자 성향 프로필 구성 → 생성형 AI 기반 투자 가설 생성 "
    "→ JSON 구조화 → 스키마 검증 → 팩터 화이트리스트 검증 → 유효한 전략만 선택 → 팩터 합성 점수 계산 → "
    "종목 선정 → 백테스트 → 성과·위험 지표 계산 → 초보자용 자연어 설명 (그림 1). Streamlit 기반 UI가 인트로, 인터뷰, "
    "가설 생성, 가설 카드 선택, 백테스트 결과의 다섯 화면으로 이 흐름을 구현한다."))
paras.append(p("a3",
    "인터뷰는 월 투자금, 목표 수익률, 투자 기간, 손실 감내도, 관심 분야의 5문항으로 구성되며, “팩터”나 “리밸런싱” "
    "같은 전문 용어를 사용하지 않는다. 인터뷰 응답은 프로필로 구성되어 가설 생성 단계의 입력이 된다."))
paras.append(p("1", "3.2 검증 게이트"))
paras.append(p("a3",
    "생성형 AI(가설 생성 단계에서는 claude-opus-5 모델)가 만든 JSON 출력은 곧바로 백테스트 엔진에 전달되지 않는다. 검증 게이트는 "
    "(1) JSON 파싱 가능 여부, (2) 필수 필드 존재 여부, (3) 10개 항목으로 구성된 팩터 화이트리스트(PER, PBR, EV/EBITDA, ROE, "
    "잉여현금흐름, 부채비율, 시가총액, EPS·순이익·영업이익 성장률) 소속 여부, (4) 가중치가 0이 아닌 숫자이며 절댓값이 3.0을 넘지 않는지, "
    "(5) 유효한 가설이 최소 1개 이상인지를 순서대로 확인한 뒤에만 백테스트로 전달한다. 검증에 실패하면 오류 내용을 포함해 1회 재생성을 "
    "시도하고, 2회 연속 실패 시 규칙 기반 폴백으로 전환한다. 기능 검증에서 화이트리스트에 없는 임의의 팩터(예: 존재하지 않는 지표명)를 "
    "포함한 가설을 입력했을 때 해당 가설만 차단되고, 정상적으로 구성된 3개 가설은 모두 통과해 백테스트까지 실행됨을 확인했다."))
paras.append(p("1", "3.3 백테스트 엔진"))
paras.append(p("a3",
    "백테스트 엔진은 매 시점 시가총액 상위 종목으로 유니버스를 제한한 뒤, 각 팩터의 횡단면 순위 백분위(순위를 0~1로 환산 후 0.5를 뺀 값)"
    "에 부호가 있는 가중치를 곱해 합산한 합성 점수를 계산한다. 여러 특성(팩터)의 횡단면 차이로 종목 간 기대수익률 차이를 설명하려는 이러한 "
    "접근은 실증 자산가격결정 문헌의 전통을 따른다[11] — 다만 본 시스템은 회귀 기반 팩터 유의성 검정을 수행하지 않고, 사전에 정의된 "
    "팩터 화이트리스트를 규칙에 따라 조합할 뿐이므로 학술적 팩터 모델과 동일한 수준의 통계적 근거를 갖는다고 확대 해석하지 않는다. 순위 "
    "백분위를 사용하는 것은 시가총액·현금흐름처럼 분포가 한쪽으로 치우친 팩터에서 표준화 점수(z-score)가 소수 종목에 의해 왜곡되는 문제를 "
    "피하기 위함이다. 합성 점수 상위 종목을 월간 리밸런싱 주기로 선택하며, 신규 편입 비중에 비례해 거래비용(기본 20bp)을 수익률에서 "
    "차감한다. 이렇게 계산된 월간 수익률로부터 연평균복리수익률(CAGR), 최대낙폭(MDD), 연변동성, 샤프비율을 산출하고, 매월 일정 금액을 "
    "납입하는 적립식(DCA) 투자 시뮬레이션도 함께 제공한다."))
paras.append(p("a3",
    "다만 본 백테스트는 여러 팩터 조합을 시도한 뒤 결과가 좋은 조합을 선택하는 과정에서 발생하는 선택 편향이나 표본 내 과최적화를 "
    "통계적으로 보정하지 않는다. 다수의 전략 후보를 비교할 때 최고 성과 전략의 샤프비율이 실제보다 과대평가될 수 있다는 지적[12]을 "
    "고려하면, 본 시스템이 제시하는 3개 가설의 백테스트 성과 차이는 통계적으로 유의한 차이라기보다 참고용 비교로 해석해야 한다. 사용자가 "
    "세 가설 중 성과가 더 좋아 보이는 것을 최종 선택하는 과정 자체도, 다중 후보 중 최선을 고르는 것과 유사한 형태의 선택 편향을 내포할 수 "
    "있다."))
paras.append(p("a3",
    "세 가지 방법론적 단순화를 추가로 명시한다. 첫째, 샤프비율은 무위험이자율을 차감하지 않은 총수익률 기준으로 계산되며, 이는 "
    "초과수익률을 기준으로 하는 표준적 정의와 다르다. 둘째, 거래비용 20bp는 실증적으로 추정된 시장 체결비용이 아니라 엔진에 설정된 "
    "기본값이다. 이러한 단순화는 초보자에게 개념을 소개하는 교육용 지표로는 무리가 없으나, 정밀한 성과 비교를 위한 지표로 확대 해석해서는 "
    "안 된다."))
paras.append(p("1", "3.4 이중 폴백 구조"))
paras.append(p("a3",
    "시스템은 두 지점에서 외부 API 의존성에 대한 폴백을 둔다. 가설 생성 단계에서는 API 키 부재, 네트워크 오류, 모델의 응답 거부 등 "
    "광범위한 예외 상황에서 사전에 정의된 위험 성향별 팩터 조합(안정/중립/공격 3종)으로 대체되는 규칙 기반 생성 경로가 실행된다. 결과 "
    "설명 단계에서도 동일한 예외 상황에서 사전 정의된 문장 템플릿으로 대체된다. 두 폴백 모두 사용자에게 오류 화면을 보여주지 않고 동일한 "
    "화면 흐름을 유지한 채 대체 콘텐츠를 제공하며, UI는 폴백이 실행되었다는 사실을 안내 문구로 표시한다. 이는 단순한 예외 처리가 아니라, "
    "API 키가 없는 데모 환경이나 네트워크 장애 상황에서도 사용자가 서비스의 핵심 흐름을 끝까지 경험할 수 있도록 하는 서비스 연속성 설계로 "
    "볼 수 있다."))
paras.append(p("1", "3.5 포용적 UI 및 결과 설명"))
paras.append(p("a3",
    "3.2절의 검증 게이트는 안전장치인 동시에 운영 포용성의 기반이기도 하다 — 사용자가 검증 로직 자체를 이해하거나 신뢰할 필요 없이, "
    "화이트리스트를 벗어난 출력이 자동으로 걸러지기 때문이다. 본 연구는 포용성을 지식·언어·기술·운영 네 관점으로 구분해 정의한다. 지식 "
    "포용성은 인터뷰 문항이 전문 용어 없이 일상어로 구성된 것으로, 언어 포용성은 결과 설명이 비유를 사용해 초보자 눈높이로 작성되는 것으로, "
    "기술 포용성은 사용자가 조건식을 직접 작성하지 않고 버튼 클릭만으로 전략 생성부터 백테스트까지 완결되는 것으로, 운영 포용성은 앞서 "
    "서술한 이중 폴백 구조로 구현되어 있다. 결과 화면에는 항상 교육 목적·비권유 고지와, 소액·저경험 사용자에 대해서는 모의투자를 권하는 "
    "문구가 표시된다. 다만 이러한 설계가 실제 사용자의 이해도나 접근성을 개선하는지는 사용성 실험으로 확인되지 않았으며, 본 연구에서는 이를 "
    "검증된 효과가 아니라 설계 목표로 명시한다."))
paras.append(empty())

# ---- Figure placeholder marker (inserted by build_docx_image.py) ----
paras.append("__FIGURE__")
paras.append(p("a7", "(그림 1) AI 퀀트 메이커의 전체 시스템 구조"))
paras.append(empty())

# ---- 4. 구현 및 기능 검증 ----
paras.append(p("1", "4. 구현 및 기능 검증"))
paras.append(p("1", "4.1 기능 검증 결과"))
paras.append(p("a3",
    "현재 코드베이스에서 수행 완료된 검증은 다음과 같다. 첫째, 팩터 화이트리스트에 없는 팩터를 포함한 가설이 검증 게이트에서 차단되고 "
    "나머지 정상 가설만 통과함을 스모크 테스트로 확인했다. 둘째, 통과된 가설이 백테스트 엔진에서 실제로 실행되어 CAGR, MDD, 샤프비율, "
    "변동성, 적립식 평가액을 포함한 결과를 반환함을 확인했다. 셋째, 실데이터 파일이 존재하면 이를 우선 사용하고 없으면 합성 데이터로 자동 "
    "대체하는 경로가 코드에 구현되어 있다."))
paras.append(p("1", "4.2 가설 생성 스킬의 출력 품질 비교"))
paras.append(p("a3",
    "가설 생성 로직의 시스템 프롬프트로 사용되는 스킬 문서의 유무에 따른 출력 품질을 세 가지 사용자 시나리오(고등학생 소액·안전 성향, "
    "표준 안정 성향, 공격적 성장 성향)에 대해 각 1회씩 비교했다. 사전 정의된 9개 평가 항목(가설 3개 스펙트럼 구성, 팩터 조건식 포함 여부, "
    "유효한 팩터 키만 사용 여부, 리스크 시나리오 포함 여부, 투자 유의 문구 포함 여부, 특정 종목명 미언급, 초보자 대상 인터뷰 반영, 전문 "
    "용어 풀이 여부, 가정한 기본값 명시 여부) 기준 통과율은 스킬 적용 시 세 시나리오 모두 100%였고, 미적용 시 33~44%(평균 36.7%)였다. "
    "이 비교는 세 시나리오 각각 1회 실행한 결과이며 반복 측정에 따른 분산은 확인하지 않았다. 또한 실행에 사용된 모델명은 벤치마크 기록에 "
    "남아있지 않아, 이 수치를 특정 모델의 성능으로 일반화하지 않는다. 이 결과는 전체 서비스가 아니라 가설 생성 단계 하나에 대한 평가다."))
paras.append(p("a3",
    "스킬 미적용 시의 실패 양상은 정성적으로도 관찰된다. 예를 들어 공격적 성장 성향 시나리오에서 스킬 없이 생성된 답변은 나스닥100 "
    "40%·S&P500 20% 배분과 함께 QQQ, VOO 같은 특정 상품 티커를 직접 추천했다. 이는 본 시스템이 “종목·상품을 직접 추천하지 않고 "
    "선정 규칙만 제시한다”는 설계 원칙을, 그리고 검증 게이트를 실행 단계뿐 아니라 가설 생성 단계 자체의 시스템 프롬프트 설계에도 "
    "반영해야 하는 이유를 뒷받침하는 사례다."))
paras.append(p("1", "4.3 평가 범위의 한계"))
paras.append(p("a3",
    "본 연구의 기능 검증은 다음 범위로 제한된다. 첫째, 기본 백테스트 데이터는 2015년~2025년 구간에 대해 통계적으로 설계된 300개 가상 "
    "종목의 합성 패널이며, 실데이터 연동은 공개 API의 무료 제공 범위 내에서 약 40개 대형주에 한해 시범적으로 이루어졌고 연간 재무 지표를 "
    "월별로 전진 채움(forward-fill)한 근사치를 사용한다. 둘째, 기능 검증에 사용된 테스트는 pytest 기반 단위 테스트가 아니라 스크립트 "
    "형태의 스모크 테스트 2건이다. 셋째, RQ3(위험 이해 지원)에 대한 실제 사용자 실험은 수행되지 않았다."))
paras.append(empty())

# ---- 5. 논의 및 한계 ----
paras.append(p("1", "5. 논의 및 한계"))
paras.append(p("a3",
    "본 연구가 제시한 검증 게이트와 이중 폴백 구조는 RQ1, RQ2에 대해 기술적으로 동작함을 확인시켜 준다 — 자연어 인터뷰의 결과가 "
    "실제로 실행 가능한 팩터 조건식으로 변환되며, 화이트리스트를 벗어난 출력은 실행 전에 차단된다. 그러나 몇 가지 한계가 있다. 실데이터 "
    "연동이 약 40종목 규모의 시범 단계에 머물러 있어, 기본 데모 경로는 여전히 합성 데이터에 의존한다. 백테스트 성과는 선택 편향과 "
    "과최적화를 보정하지 않고 샤프비율·거래비용 등에 단순화된 가정을 두고 있으므로(3.3절) 절대적 성과로 해석되어서는 안 된다. 결과 설명이 "
    "실제로 초보자의 이해도나 위험 인지를 개선하는지(RQ3)는 검증되지 않았으며, 초보자 과업 성공률, 위험 인지 정확도, 시스템 사용성 척도 "
    "등을 이용한 사용자 연구가 향후 과제로 남는다. 미성년자 배려 기능도 실제 연령 인증이 아니라 월 투자금 기준의 추정에 근거하므로, 이를 "
    "확대 해석하지 않는다. 자동매매 연동은 경쟁 서비스와 달리 본 시스템의 설계 범위에서 명시적으로 제외되어 있으며, 이는 안전 설계이자 "
    "동시에 기능적 제약이다."))
paras.append(empty())

# ---- 6. 결론 ----
paras.append(p("1", "6. 결론"))
paras.append(p("a3",
    "본 연구는 퀀트 투자 지식이 없는 사용자가 자연어 인터뷰만으로 투자 가설을 생성하고, 생성형 AI의 출력을 실행 전에 검증하며, 외부 API "
    "장애에도 서비스 연속성을 유지하는 시스템을 구현하고 그 동작을 기능 검증으로 확인하였다. 검증되지 않은 부분 — 특히 실제 사용자의 "
    "이해도·위험 인지 개선 효과와 실데이터 전체 유니버스에 대한 성과 — 은 향후 사용자 연구와 데이터 확장을 통해 검증해야 할 과제로 "
    "남긴다."))
paras.append(empty())

# ---- 참고문헌 ----
paras.append(p("a6", "참 고 문 헌"))
refs = [
 "[1] 인텔리퀀트 공식 홈페이지, (주)인텔리퀀트, 2026년 08월 01일 접속, https://www.intelliquant.ai/",
 "[2] 젠포트(GenPort) 공식 홈페이지, 뉴지스탁, 2026년 08월 01일 접속, https://genport.newsystock.com/",
 "[3] Björn Binzer, Edona Elshan, Daniel Fürstenau, Till J. Winkler, Establishing a Low-Code/No-Code-Enabled Citizen Development Strategy, MIS Quarterly Executive, 23, 3, 253-273, 2024.",
 "[4] Panos Ipeirotis, Haotian Zheng, Natural Language Interfaces for Databases: What Changes for SQL-Literate Users?, arXiv:2511.14718, 2025.",
 "[5] Ben Shneiderman, Human-Centered Artificial Intelligence: Reliable, Safe & Trustworthy, International Journal of Human-Computer Interaction, 36, 6, 495-504, 2020.",
 "[6] Yi Dong, Ronghui Mu, Yanghao Zhang, Siqi Sun, Tianle Zhang, Changshun Wu, Gaojie Jin, Yi Qi, Jinwei Hu, Jie Meng, Saddek Bensalem, Xiaowei Huang, Safeguarding Large Language Models: A Survey, arXiv:2406.02622, 2024.",
 "[7] Giulia Vilone, Francesco Sovrano, Michael Lognoul, On the Explainability of Financial Robo-Advice Systems, Explainable Artificial Intelligence — Second World Conference (xAI 2024), Valletta, Malta, 2024, 219-242.",
 "[8] Chukwunonso Henry Nwokoye, Maria J. P. Peixoto, Akriti Pandey, Lauren Pardy, Mahadeo Sukhai, Peter R. Lewis, A Survey of Accessible Explainable Artificial Intelligence Research, IEEE Transactions on Technology and Society, 2025.",
 "[9] Jan Grudniewicz, Robert Ślepaczuk, Application of Machine Learning in Algorithmic Investment Strategies on Global Stock Markets, Research in International Business and Finance, 66, C, 2023.",
 "[10] 퀀터스(Quantus) 공식 홈페이지, [운영사 확인 필요], 2026년 08월 01일 접속, https://www.quantus.kr/en",
 "[11] Eugene F. Fama, Kenneth R. French, The Cross-Section of Expected Stock Returns, The Journal of Finance, 47, 2, 427-465, 1992.",
 "[12] David H. Bailey, Marcos López de Prado, The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality, The Journal of Portfolio Management, 40, 5, 94-107, 2014.",
]
for r in refs:
    paras.append(p("a3", r))

body_xml = "".join(paras)

# Save the placeholder-marked body for the image-insertion step
with open("body_with_marker.xml", "w", encoding="utf-8") as f:
    f.write(body_xml)

print("Paragraphs generated:", len(paras))
print("Body length:", len(body_xml))
