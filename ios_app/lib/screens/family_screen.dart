import 'package:flutter/material.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

class FamilyScreen extends StatefulWidget {
  const FamilyScreen({super.key});

  @override
  State<FamilyScreen> createState() => _FamilyScreenState();
}

class _FamilyScreenState extends State<FamilyScreen> {
  bool _immediate = true;
  bool _weekly = true;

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
                  const Text('가족 보호', style: CallSafeType.screenTitle),
                  Text('가족과 함께 더 안전하게 지켜요', style: CallSafeType.body.copyWith(color: Brand.inkMuted)),
                  const SizedBox(height: 16),
                  Container(
                    decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(18), border: Border.all(color: Brand.line)),
                    child: Column(
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 9),
                          decoration: const BoxDecoration(
                            color: Brand.ledgerLight,
                            borderRadius: BorderRadius.vertical(top: Radius.circular(18)),
                          ),
                          child: Row(
                            children: [
                              const Icon(Icons.check_circle, color: Brand.ledger, size: 14),
                              const SizedBox(width: 6),
                              Text('연결된 보호자 · 1명', style: CallSafeType.caption.copyWith(color: Brand.ledger, fontWeight: FontWeight.bold)),
                            ],
                          ),
                        ),
                        Padding(
                          padding: const EdgeInsets.all(18),
                          child: Row(
                            children: [
                              Container(
                                width: 52,
                                height: 52,
                                decoration: const BoxDecoration(color: Color(0xFFF0E4D2), shape: BoxShape.circle),
                                alignment: Alignment.center,
                                child: const Text('👩', style: TextStyle(fontSize: 24)),
                              ),
                              const SizedBox(width: 14),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Text('딸 · 김민지', style: CallSafeType.emphasis),
                                    Row(
                                      children: [
                                        Container(width: 7, height: 7, decoration: BoxDecoration(color: Sem.safe.dot, shape: BoxShape.circle)),
                                        const SizedBox(width: 6),
                                        const Text('카카오톡으로 알림 받는 중', style: CallSafeType.caption),
                                      ],
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  DottedAddButton(onTap: () {}),
                  const SizedBox(height: 12),
                  Container(
                    decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(18), border: Border.all(color: Brand.line)),
                    child: Column(
                      children: [
                        const Padding(
                          padding: EdgeInsets.symmetric(horizontal: 18, vertical: 13),
                          child: Align(alignment: Alignment.centerLeft, child: Text('알림 설정', style: CallSafeType.emphasis)),
                        ),
                        const Divider(height: 1, color: Brand.line),
                        _ToggleRow(
                          label: '위험 번호 연결 시 즉시 알림',
                          sub: '전화를 받자마자 보호자에게 알려드려요',
                          value: _immediate,
                          onChanged: (v) => setState(() => _immediate = v),
                        ),
                        const Divider(height: 1, color: Brand.line),
                        _ToggleRow(
                          label: '매주 확인 요약 보내기',
                          sub: '일주일에 한 번, 카카오톡으로 요약을 보내요',
                          value: _weekly,
                          onChanged: (v) => setState(() => _weekly = v),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
                    decoration: BoxDecoration(color: Brand.ledgerLight, borderRadius: BorderRadius.circular(14)),
                    child: Text('보호자가 알림을 받으면 같이 상황을 확인하고 도움을 줄 수 있어요.', style: CallSafeType.subcopy.copyWith(color: Brand.ledger)),
                  ),
                  const SizedBox(height: 16),
                ],
              ),
            ),
            const BottomNavBar(currentRoute: '/family'),
          ],
        ),
      ),
    );
  }
}

class _ToggleRow extends StatelessWidget {
  const _ToggleRow({required this.label, required this.sub, required this.value, required this.onChanged});
  final String label;
  final String sub;
  final bool value;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 8),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label, style: CallSafeType.body.copyWith(fontWeight: FontWeight.w600)),
                Text(sub, style: CallSafeType.caption),
              ],
            ),
          ),
          Switch(value: value, onChanged: onChanged, activeThumbColor: Brand.ledger),
        ],
      ),
    );
  }
}

class DottedAddButton extends StatelessWidget {
  const DottedAddButton({super.key, required this.onTap});
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Brand.ledgerLight,
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: onTap,
        child: Container(
          height: 58,
          decoration: BoxDecoration(border: Border.all(color: Brand.ledgerMid, width: 1.5), borderRadius: BorderRadius.circular(16)),
          alignment: Alignment.center,
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.add, color: Brand.ledger, size: 20),
              const SizedBox(width: 8),
              Text('보호자 추가하기', style: CallSafeType.emphasis.copyWith(color: Brand.ledger)),
            ],
          ),
        ),
      ),
    );
  }
}
