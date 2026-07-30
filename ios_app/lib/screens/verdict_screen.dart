import 'package:flutter/material.dart';
import '../models/check_result.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';
import '../widgets/stamp.dart';

class _Preset {
  const _Preset(this.headline);
  final String headline;
}

_Preset _presetFor(Sem sem) => switch (sem) {
      Sem.danger => const _Preset('위험한 번호예요'),
      Sem.caution => const _Preset('아직 확인 중이에요'),
      Sem.safe => const _Preset('안전한 번호예요'),
    };

class VerdictScreen extends StatelessWidget {
  const VerdictScreen({super.key, required this.result});
  final CheckResult result;

  @override
  Widget build(BuildContext context) {
    final preset = _presetFor(result.type);

    return Scaffold(
      backgroundColor: Brand.paper,
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 6, 20, 10),
              child: Row(
                children: [
                  InkWell(
                    onTap: () => Navigator.of(context).pushReplacementNamed('/home'),
                    child: Container(
                      width: 38,
                      height: 38,
                      decoration: const BoxDecoration(color: Brand.line, shape: BoxShape.circle),
                      alignment: Alignment.center,
                      child: const Icon(Icons.close, color: Brand.inkMid, size: 18),
                    ),
                  ),
                  const SizedBox(width: 10),
                  const Text('확인 결과', style: CallSafeType.emphasis),
                ],
              ),
            ),
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 24),
                child: Column(
                  children: [
                    Container(
                      width: double.infinity,
                      padding: const EdgeInsets.symmetric(vertical: 28, horizontal: 20),
                      decoration: BoxDecoration(color: result.type.bg, borderRadius: BorderRadius.circular(20)),
                      child: Column(
                        children: [
                          VerdictStamp(type: result.type),
                          const SizedBox(height: 14),
                          Text(preset.headline, style: CallSafeType.screenTitle.copyWith(color: result.type.text)),
                          const SizedBox(height: 6),
                          Text(result.subject, style: CallSafeType.subcopy.copyWith(color: result.type.text, fontWeight: FontWeight.w600)),
                        ],
                      ),
                    ),
                    const SizedBox(height: 14),
                    CallSafeCard(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('콜세이프가 확인한 내용', style: CallSafeType.caption.copyWith(color: Brand.ledger, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 10),
                          Text(result.note, style: CallSafeType.body),
                          if (result.evidence.isNotEmpty) ...[
                            const SizedBox(height: 12),
                            const Divider(color: Brand.line, height: 1),
                            const SizedBox(height: 12),
                            for (final (k, v) in result.evidence)
                              Padding(
                                padding: const EdgeInsets.only(bottom: 8),
                                child: Row(
                                  children: [
                                    Container(width: 8, height: 8, decoration: BoxDecoration(color: result.type.dot, shape: BoxShape.circle)),
                                    const SizedBox(width: 8),
                                    Text.rich(
                                      TextSpan(
                                        style: CallSafeType.subcopy.copyWith(color: Brand.ink),
                                        children: [
                                          TextSpan(text: '$k: '),
                                          TextSpan(text: v, style: const TextStyle(fontWeight: FontWeight.bold)),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                          ],
                        ],
                      ),
                    ),
                    const Spacer(),
                    Padding(
                      padding: const EdgeInsets.only(bottom: 24),
                      child: Column(
                        children: [
                          if (result.type == Sem.danger) ...[
                            CallSafeButton(label: '신고하기', variant: ButtonVariant.danger, onTap: () {}),
                            const SizedBox(height: 10),
                          ],
                          CallSafeButton(label: '가족에게 알리기', icon: Icons.people_outline, onTap: () {}),
                          const SizedBox(height: 10),
                          CallSafeButton(
                            label: result.type == Sem.safe ? '확인했어요' : '괜찮아요, 무시할게요',
                            variant: ButtonVariant.secondary,
                            onTap: () => Navigator.of(context).pushReplacementNamed('/home'),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
