import 'dart:math';
import 'package:flutter/material.dart';
import '../theme/tokens.dart';

/// The signature element: a hand-stamped verification seal, styled after Korean official-document
/// ink stamps (도장) — CallSafe's entire job is stamping a verdict onto something uncertain, so
/// this is the one place the design spends real boldness. Rotated a few degrees off-true and
/// built from concentric rings + radial notches, the way a real stamp reads as "pressed".
class VerdictStamp extends StatelessWidget {
  const VerdictStamp({super.key, required this.type, this.size = 148});

  final Sem type;
  final double size;

  @override
  Widget build(BuildContext context) {
    return Transform.rotate(
      angle: -6 * pi / 180,
      child: CustomPaint(
        size: Size(size, size),
        painter: _StampPainter(type: type),
      ),
    );
  }
}

class _StampPainter extends CustomPainter {
  _StampPainter({required this.type});
  final Sem type;

  static const _notchCount = 20;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final outerR = size.width / 2 - 4;
    final innerR = outerR - 10;
    final color = type.dot;

    canvas.drawCircle(center, outerR, Paint()..color = color..style = PaintingStyle.stroke..strokeWidth = 2.5);
    canvas.drawCircle(center, innerR, Paint()..color = color..style = PaintingStyle.stroke..strokeWidth = 1.4);

    final notchPaint = Paint()
      ..color = color.withValues(alpha: 0.55)
      ..strokeWidth = 1.4;
    for (var i = 0; i < _notchCount; i++) {
      final angle = (i / _notchCount) * 2 * pi;
      final p1 = center + Offset(cos(angle), sin(angle)) * (outerR + 3);
      final p2 = center + Offset(cos(angle), sin(angle)) * (outerR - 2);
      canvas.drawLine(p1, p2, notchPaint);
    }

    final textPainter = TextPainter(
      text: TextSpan(
        text: type.label,
        style: TextStyle(
          fontFamily: displayFontFamily,
          fontWeight: FontWeight.bold,
          fontSize: size.width * 0.24,
          color: color,
          letterSpacing: 2,
        ),
      ),
      textAlign: TextAlign.center,
      textDirection: TextDirection.ltr,
    )..layout();
    textPainter.paint(canvas, center - Offset(textPainter.width / 2, textPainter.height / 2));
  }

  @override
  bool shouldRepaint(covariant _StampPainter oldDelegate) => oldDelegate.type != type;
}
