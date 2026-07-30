import 'package:flutter/material.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  static const _permissions = [
    (Icons.message_outlined, '문자 정크함 자동 분류'),
    (Icons.phone_outlined, '전화 스팸 라벨 표시'),
    (Icons.ios_share_outlined, '캡처 공유로 확인'),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Brand.paper,
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: ListView(
                padding: const EdgeInsets.symmetric(horizontal: 24),
                children: [
                  const SizedBox(height: 8),
                  const Text('설정', style: CallSafeType.screenTitle),
                  const SizedBox(height: 16),
                  Container(
                    decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(18), border: Border.all(color: Brand.line)),
                    child: Column(
                      children: [
                        const Padding(
                          padding: EdgeInsets.symmetric(horizontal: 18, vertical: 13),
                          child: Align(alignment: Alignment.centerLeft, child: Text('허용된 확장 기능', style: CallSafeType.emphasis)),
                        ),
                        const Divider(height: 1, color: Brand.line),
                        for (final (icon, label) in _permissions)
                          Padding(
                            padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
                            child: Row(
                              children: [
                                Container(
                                  width: 36,
                                  height: 36,
                                  decoration: BoxDecoration(color: Brand.ledgerLight, borderRadius: BorderRadius.circular(10)),
                                  alignment: Alignment.center,
                                  child: Icon(icon, size: 18, color: Brand.ledger),
                                ),
                                const SizedBox(width: 12),
                                Expanded(child: Text(label, style: CallSafeType.body)),
                                Text('켜짐', style: CallSafeType.caption.copyWith(color: Sem.safe.text, fontWeight: FontWeight.bold)),
                              ],
                            ),
                          ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  Material(
                    color: Brand.card,
                    borderRadius: BorderRadius.circular(18),
                    child: InkWell(
                      borderRadius: BorderRadius.circular(18),
                      onTap: () => Navigator.of(context).pushNamed('/onboarding'),
                      child: Container(
                        decoration: BoxDecoration(borderRadius: BorderRadius.circular(18), border: Border.all(color: Brand.line)),
                        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
                        child: Row(
                          children: const [
                            Expanded(child: Text('권한 설명 다시 보기', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: Brand.ink))),
                            Icon(Icons.chevron_right, color: Brand.lineDark),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 24),
                  Column(
                    children: [
                      Container(
                        width: 44,
                        height: 44,
                        decoration: const BoxDecoration(color: Brand.ledgerLight, shape: BoxShape.circle),
                        alignment: Alignment.center,
                        child: const Icon(Icons.shield_outlined, color: Brand.ledger, size: 20),
                      ),
                      const SizedBox(height: 8),
                      const Text('콜세이프', style: CallSafeType.emphasis),
                      const Text('v0.1.0 (iOS) · 한신대 ABC 해커톤 2026', style: CallSafeType.caption),
                    ],
                  ),
                  const SizedBox(height: 24),
                ],
              ),
            ),
            const BottomNavBar(currentRoute: '/settings'),
          ],
        ),
      ),
    );
  }
}
