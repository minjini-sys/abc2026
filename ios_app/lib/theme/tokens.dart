import 'package:flutter/widgets.dart';

/// Brand palette — mirrors frontend/src/app/lib/tokens.ts (`C`) and
/// android/.../ui/theme/Color.kt (`Brand`).
class Brand {
  static const teal = Color(0xFF1B6E8C);
  static const tealDark = Color(0xFF124E65);
  static const tealLight = Color(0xFFE8F4F9);
  static const tealMid = Color(0xFF4A9EB5);
  static const warm = Color(0xFFF5F3EF);
  static const card = Color(0xFFFFFFFF);
  static const near = Color(0xFF1A1A1C);
  static const mid = Color(0xFF4A4A52);
  static const muted = Color(0xFF6B7280);
  static const line = Color(0xFFE2DED8);
  static const lineDark = Color(0xFFC8C4BE);
}

/// Semantic — intentionally NOT derived from the brand palette.
enum Sem {
  danger('위험', Color(0xFFFEF2F2), Color(0xFF991B1B), Color(0xFFFECACA), Color(0xFFEF4444), Color(0xFFF87171)),
  caution('주의', Color(0xFFFFFBEB), Color(0xFF92400E), Color(0xFFFDE68A), Color(0xFFF59E0B), Color(0xFFFCD34D)),
  safe('안전', Color(0xFFECFDF5), Color(0xFF065F46), Color(0xFFA7F3D0), Color(0xFF10B981), Color(0xFF34D399));

  const Sem(this.label, this.bg, this.text, this.chip, this.dot, this.bar);

  final String label;
  final Color bg;
  final Color text;
  final Color chip;
  final Color dot;
  final Color bar;

  static Sem fromWire(String value) => Sem.values.firstWhere(
        (s) => s.name == value,
        orElse: () => Sem.caution,
      );
}

/// Type scale — mirrors the "TYPOGRAPHY" panel in the design-system gallery.
class CallSafeType {
  static const screenTitle = TextStyle(fontSize: 26, fontWeight: FontWeight.w800, height: 1.3, color: Brand.near);
  static const sectionHead = TextStyle(fontSize: 21, fontWeight: FontWeight.w800, height: 1.3, color: Brand.near);
  static const emphasis = TextStyle(fontSize: 18, fontWeight: FontWeight.w700, height: 1.3, color: Brand.near);
  static const body = TextStyle(fontSize: 17, fontWeight: FontWeight.w400, height: 1.5, color: Brand.near);
  static const subcopy = TextStyle(fontSize: 15, fontWeight: FontWeight.w400, height: 1.5, color: Brand.muted);
  static const caption = TextStyle(fontSize: 13, fontWeight: FontWeight.w400, height: 1.4, color: Brand.muted);
}
