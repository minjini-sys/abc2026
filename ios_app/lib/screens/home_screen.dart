import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/check_result.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final today = DateFormat('yyyy년 M월 d일 EEEE', 'ko_KR').format(DateTime.now());

    return Scaffold(
      backgroundColor: Brand.paper,
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: ListView(
                padding: EdgeInsets.zero,
                children: [
                  Padding(
                    padding: const EdgeInsets.fromLTRB(24, 8, 24, 14),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(today, style: CallSafeType.caption),
                            const SizedBox(height: 2),
                            const Text('안녕하세요, 박영수 님', style: CallSafeType.sectionHead),
                          ],
                        ),
                        Container(
                          width: 44,
                          height: 44,
                          decoration: const BoxDecoration(color: Brand.ledgerLight, shape: BoxShape.circle),
                          alignment: Alignment.center,
                          child: const Icon(Icons.shield_outlined, color: Brand.ledger, size: 20),
                        ),
                      ],
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 20),
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(20),
                        gradient: const LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: [Brand.ledger, Brand.ledgerDark],
                        ),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Container(
                                width: 20,
                                height: 20,
                                decoration: const BoxDecoration(color: Color(0xFF2ADCC8), shape: BoxShape.circle),
                                alignment: Alignment.center,
                                child: const Icon(Icons.check, color: Brand.ledgerDark, size: 11),
                              ),
                              const SizedBox(width: 8),
                              Text('보호 중', style: CallSafeType.caption.copyWith(color: Colors.white.withValues(alpha: 0.7), fontWeight: FontWeight.w600)),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Text('지금 안전하게 지키고 있어요', style: CallSafeType.sectionHead.copyWith(color: Colors.white)),
                          const SizedBox(height: 5),
                          Text('문자 정크함과 전화 스팸 라벨을 통해 지키고 있어요', style: CallSafeType.subcopy.copyWith(color: Colors.white.withValues(alpha: 0.6))),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: Row(
                      children: [
                        for (final (value, sub) in const [('47건', '이달 안전 확인'), ('3건', '이달 위험 차단'), ('23일', '총 보호 기간')])
                          Expanded(
                            child: Container(
                              margin: const EdgeInsets.only(right: 8),
                              padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
                              decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(14), border: Border.all(color: Brand.line)),
                              child: Column(
                                children: [
                                  Text(value, style: CallSafeType.sectionHead.copyWith(color: Brand.ledger, fontSize: 22)),
                                  const SizedBox(height: 4),
                                  Text(sub, style: CallSafeType.caption, textAlign: TextAlign.center),
                                ],
                              ),
                            ),
                          ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 14),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: Container(
                      decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(18), border: Border.all(color: Brand.line)),
                      child: Column(
                        children: [
                          Padding(
                            padding: const EdgeInsets.fromLTRB(18, 14, 18, 12),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                const Text('최근 확인 내역', style: CallSafeType.emphasis),
                                TextButton(
                                  onPressed: () => Navigator.of(context).pushReplacementNamed('/history'),
                                  child: Text('전체 보기', style: CallSafeType.caption.copyWith(color: Brand.ledger, fontWeight: FontWeight.w600)),
                                ),
                              ],
                            ),
                          ),
                          for (final r in demoRecent)
                            InkWell(
                              onTap: () => Navigator.of(context).pushNamed('/verdict', arguments: r),
                              child: Padding(
                                padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 13),
                                child: Row(
                                  children: [
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children: [
                                          Text(r.subject, style: CallSafeType.body.copyWith(fontWeight: FontWeight.bold)),
                                          Text('${r.time} · ${r.note}', style: CallSafeType.caption),
                                        ],
                                      ),
                                    ),
                                    SemChip(r.type),
                                  ],
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 24),
                    child: CallSafeButton(
                      label: '직접 확인하기',
                      icon: Icons.search,
                      onTap: () => Navigator.of(context).pushNamed('/manual-check'),
                    ),
                  ),
                  const SizedBox(height: 16),
                ],
              ),
            ),
            const BottomNavBar(currentRoute: '/home'),
          ],
        ),
      ),
    );
  }
}
