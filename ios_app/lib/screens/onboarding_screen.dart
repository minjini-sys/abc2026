import 'package:flutter/material.dart';
import '../data/onboarding_prefs.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

class OnboardingStep {
  const OnboardingStep(this.icon, this.title, this.why, this.assurance);
  final IconData icon;
  final String title;
  final String why;
  final String assurance;
}

// iOS는 안드로이드처럼 백그라운드에서 전부 자동으로 읽을 수 없습니다 — Apple 정책상
// 문자 내용 직접 읽기·화면 백그라운드 감시가 막혀 있어서, 각 단계가 실제로 가능한 범위로
// 다시 설계했습니다.
const _steps = [
  OnboardingStep(
    Icons.message_outlined,
    '문자함에 정크로 자동 분류해드려요',
    'iOS 메시지 필터 확장을 켜두면, 위험한 문자가 오는 즉시 정크함으로 자동 분류돼요. '
        '문자 내용을 저장하거나 다른 곳으로 보내지 않아요.',
    '분류만 하고, 실제 내용은 확장 프로그램 안에서만 처리돼요.',
  ),
  OnboardingStep(
    Icons.phone_outlined,
    '전화 앱에 위험 번호를 표시해드려요',
    '전화가 오면 iOS 전화 앱이 직접 "스팸 의심" 라벨을 보여줘요. 실시간으로 서버에 물어보는 '
        '방식이 아니라, 저희가 확인한 위험 번호 목록을 주기적으로 전화 앱에 등록해두는 방식이에요.',
    '번호만 등록되고, 통화 내용은 확인하지 않아요.',
  ),
  OnboardingStep(
    Icons.ios_share_outlined,
    '캡처한 화면은 공유로 확인해드려요',
    'Apple 정책상 다른 앱에서 찍은 캡처를 자동으로 볼 수는 없어요. 대신 캡처 후 "공유하기"로 '
        '콜세이프를 선택하면 바로 확인해드려요.',
    '공유해주신 화면만 그 순간 확인하고 저장하지 않아요.',
  ),
];

class OnboardingScreen extends StatefulWidget {
  const OnboardingScreen({super.key});

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  int _step = 0;

  void _next() async {
    if (_step == _steps.length - 1) {
      await OnboardingPrefs.setOnboarded(true);
      if (mounted) Navigator.of(context).pushReplacementNamed('/home');
    } else {
      setState(() => _step += 1);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isLast = _step == _steps.length - 1;
    final step = _steps[_step];

    return Scaffold(
      backgroundColor: Brand.paper,
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 8, 24, 0),
              child: Row(
                children: [
                  Row(
                    children: [
                      for (var i = 0; i < _steps.length; i++)
                        Padding(
                          padding: const EdgeInsets.only(right: 5),
                          child: AnimatedContainer(
                            duration: const Duration(milliseconds: 200),
                            height: 5,
                            width: i == _step ? 28 : 8,
                            decoration: BoxDecoration(
                              color: i == _step ? Brand.ledger : Brand.lineDark,
                              borderRadius: BorderRadius.circular(3),
                            ),
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(width: 8),
                  Text('${_step + 1} / ${_steps.length}단계', style: CallSafeType.caption),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 28),
              child: Container(
                width: 108,
                height: 108,
                decoration: BoxDecoration(color: Brand.ledgerLight, borderRadius: BorderRadius.circular(30)),
                alignment: Alignment.center,
                child: Icon(step.icon, size: 48, color: Brand.ledger),
              ),
            ),
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(step.title, style: CallSafeType.screenTitle),
                    const SizedBox(height: 18),
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 18),
                      decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(18)),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('왜 필요해요?', style: CallSafeType.caption.copyWith(color: Brand.ledger, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 8),
                          Text(step.why, style: CallSafeType.body),
                        ],
                      ),
                    ),
                    const SizedBox(height: 14),
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Container(
                          width: 20,
                          height: 20,
                          margin: const EdgeInsets.only(top: 1),
                          decoration: const BoxDecoration(color: Brand.ledger, shape: BoxShape.circle),
                          alignment: Alignment.center,
                          child: const Icon(Icons.check, color: Colors.white, size: 11),
                        ),
                        const SizedBox(width: 10),
                        Expanded(child: Text(step.assurance, style: CallSafeType.subcopy.copyWith(color: Brand.inkMid))),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 16, 24, 24),
              child: Column(
                children: [
                  CallSafeButton(label: isLast ? '시작하기' : '허용하고 다음으로', icon: Icons.chevron_right, onTap: _next),
                  const SizedBox(height: 10),
                  TextButton(
                    onPressed: _next,
                    child: Text('나중에 할게요', style: CallSafeType.body.copyWith(color: Brand.inkMuted)),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
