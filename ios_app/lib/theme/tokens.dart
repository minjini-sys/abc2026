import 'package:flutter/widgets.dart';

/// Brand palette — "확인 도장" (verification seal) concept, mirrors
/// frontend/src/app/lib/tokens.ts (`C`) and android/.../ui/theme/Color.kt (`Brand`).
/// `ledger` carries everyday interactivity; `seal` is spent sparingly on the stamp motif itself
/// so it stays distinct from the `Sem.danger` semantic red.
class Brand {
  static const paper = Color(0xFFEFEAE1);
  static const paperDark = Color(0xFFE4DDCF);
  static const ink = Color(0xFF2B2621);
  static const inkMid = Color(0xFF5A5148);
  static const inkMuted = Color(0xFF7A7266);
  static const card = Color(0xFFFFFFFF);
  static const line = Color(0xFFDDD4C4);
  static const lineDark = Color(0xFFC7BBA3);

  static const ledger = Color(0xFF1F4E42);
  static const ledgerDark = Color(0xFF163A31);
  static const ledgerLight = Color(0xFFE4EEE9);
  static const ledgerMid = Color(0xFF3D7A69);

  static const seal = Color(0xFFB7391F);
  static const sealDark = Color(0xFF8C2A15);
  static const sealLight = Color(0xFFF6E4DD);
}

/// Semantic — its own family, deliberately not derived from the brand palette above.
enum Sem {
  danger('위험', Color(0xFFFBEDE8), Color(0xFF8C2A12), Color(0xFFF0C4B4), Color(0xFFC4401F), Color(0xFFD65F3C)),
  caution('주의', Color(0xFFFBF1DE), Color(0xFF7A4A0A), Color(0xFFEBCE95), Color(0xFFC68A1E), Color(0xFFD9A438)),
  safe('안전', Color(0xFFEAF2ED), Color(0xFF1F4E42), Color(0xFFB9D6C8), Color(0xFF2C6B57), Color(0xFF3D8A71));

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

/// Headlines only — bundled Noto Serif KR, the "official document" reference for the 확인 도장
/// concept (see assets/fonts, declared under this family name in pubspec.yaml). Body copy stays
/// on the system sans for legibility; this is spent with restraint.
const displayFontFamily = 'NotoSerifKR';

/// Type scale — mirrors the "TYPOGRAPHY" panel in the /gallery design-system reference.
class CallSafeType {
  static const screenTitle = TextStyle(fontFamily: displayFontFamily, fontSize: 26, fontWeight: FontWeight.bold, height: 1.3, color: Brand.ink);
  static const sectionHead = TextStyle(fontFamily: displayFontFamily, fontSize: 21, fontWeight: FontWeight.bold, height: 1.3, color: Brand.ink);
  static const emphasis = TextStyle(fontSize: 18, fontWeight: FontWeight.w700, height: 1.3, color: Brand.ink);
  static const body = TextStyle(fontSize: 17, fontWeight: FontWeight.w400, height: 1.5, color: Brand.ink);
  static const subcopy = TextStyle(fontSize: 15, fontWeight: FontWeight.w400, height: 1.5, color: Brand.inkMuted);
  static const caption = TextStyle(fontSize: 13, fontWeight: FontWeight.w400, height: 1.4, color: Brand.inkMuted);
}
