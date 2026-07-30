import 'package:flutter/material.dart';
import '../models/check_result.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  Sem? _filter;

  @override
  Widget build(BuildContext context) {
    final visible = _filter == null ? demoHistory : demoHistory.where((r) => r.type == _filter).toList();
    final filters = <(Sem?, String)>[(null, '전체'), (Sem.danger, '위험'), (Sem.caution, '주의'), (Sem.safe, '안전')];

    return Scaffold(
      backgroundColor: Brand.paper,
      body: SafeArea(
        child: Column(
          children: [
            const Padding(
              padding: EdgeInsets.fromLTRB(24, 8, 24, 10),
              child: Align(alignment: Alignment.centerLeft, child: Text('확인 기록', style: CallSafeType.screenTitle)),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 24),
              child: Row(
                children: [
                  for (final (sem, label) in filters)
                    Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: ChoiceChip(
                        label: Text(label),
                        selected: _filter == sem,
                        onSelected: (_) => setState(() => _filter = sem),
                        selectedColor: Brand.ledger,
                        backgroundColor: Brand.card,
                        side: BorderSide(color: _filter == sem ? Brand.ledger : Brand.line),
                        labelStyle: CallSafeType.subcopy.copyWith(
                          color: _filter == sem ? Colors.white : Brand.inkMuted,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            Expanded(
              child: ListView.builder(
                padding: const EdgeInsets.symmetric(horizontal: 24),
                itemCount: visible.length,
                itemBuilder: (context, i) {
                  final r = visible[i];
                  return Container(
                    margin: EdgeInsets.only(bottom: i == visible.length - 1 ? 0 : 1),
                    decoration: BoxDecoration(
                      color: Brand.card,
                      border: Border(left: BorderSide(color: r.type.bar, width: 4)),
                      borderRadius: i == 0
                          ? const BorderRadius.vertical(top: Radius.circular(18))
                          : i == visible.length - 1
                              ? const BorderRadius.vertical(bottom: Radius.circular(18))
                              : BorderRadius.zero,
                    ),
                    child: InkWell(
                      onTap: () => Navigator.of(context).pushNamed('/verdict', arguments: r),
                      child: Padding(
                        padding: const EdgeInsets.fromLTRB(14, 14, 18, 14),
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Row(
                                    children: [
                                      Text(r.subject, style: CallSafeType.body.copyWith(fontWeight: FontWeight.bold)),
                                      const SizedBox(width: 8),
                                      SemChip(r.type),
                                    ],
                                  ),
                                  Text(r.note, style: CallSafeType.subcopy.copyWith(color: Brand.inkMid)),
                                  Text(r.time, style: CallSafeType.caption),
                                ],
                              ),
                            ),
                            const Icon(Icons.chevron_right, color: Brand.lineDark),
                          ],
                        ),
                      ),
                    ),
                  );
                },
              ),
            ),
            const BottomNavBar(currentRoute: '/history'),
          ],
        ),
      ),
    );
  }
}
