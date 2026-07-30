import 'package:flutter/material.dart';
import '../theme/tokens.dart';

enum ButtonVariant { primary, secondary, danger }

class CallSafeButton extends StatelessWidget {
  const CallSafeButton({
    super.key,
    required this.label,
    this.variant = ButtonVariant.primary,
    this.icon,
    this.onTap,
  });

  final String label;
  final ButtonVariant variant;
  final IconData? icon;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final (Color bg, Color fg, Color? border) = switch (variant) {
      ButtonVariant.primary => (Brand.ledger, Colors.white, null),
      ButtonVariant.secondary => (Brand.card, Brand.ink, Brand.line),
      ButtonVariant.danger => (Sem.danger.text, Colors.white, null),
    };
    return Material(
      color: bg,
      borderRadius: BorderRadius.circular(16),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: onTap,
        child: Container(
          height: 60,
          decoration: border != null
              ? BoxDecoration(border: Border.all(color: border, width: 1.5), borderRadius: BorderRadius.circular(16))
              : null,
          alignment: Alignment.center,
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (icon != null) ...[Icon(icon, color: fg, size: 18), const SizedBox(width: 8)],
              Text(label, style: CallSafeType.emphasis.copyWith(color: fg)),
            ],
          ),
        ),
      ),
    );
  }
}

class SemChip extends StatelessWidget {
  const SemChip(this.sem, {super.key});
  final Sem sem;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
      decoration: BoxDecoration(color: sem.chip, borderRadius: BorderRadius.circular(100)),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(width: 6, height: 6, decoration: BoxDecoration(color: sem.dot, shape: BoxShape.circle)),
          const SizedBox(width: 4),
          Text(sem.label, style: CallSafeType.caption.copyWith(color: sem.text, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }
}

class CallSafeCard extends StatelessWidget {
  const CallSafeCard({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Brand.card,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: Brand.line),
      ),
      child: child,
    );
  }
}

class NavTab {
  const NavTab(this.route, this.label, this.icon);
  final String route;
  final String label;
  final IconData icon;
}

const navTabs = [
  NavTab('/home', '홈', Icons.shield_outlined),
  NavTab('/history', '기록', Icons.schedule),
  NavTab('/family', '가족', Icons.people_outline),
  NavTab('/settings', '설정', Icons.notifications_outlined),
];

class BottomNavBar extends StatelessWidget {
  const BottomNavBar({super.key, required this.currentRoute});
  final String currentRoute;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: const BoxDecoration(color: Brand.card, border: Border(top: BorderSide(color: Brand.line))),
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.only(top: 10, bottom: 6),
          child: Row(
            children: [
              for (final tab in navTabs)
                Expanded(
                  child: InkWell(
                    onTap: () {
                      if (tab.route != currentRoute) {
                        Navigator.of(context).pushReplacementNamed(tab.route);
                      }
                    },
                    child: Column(
                      children: [
                        Icon(tab.icon, size: 22, color: tab.route == currentRoute ? Brand.ledger : Brand.inkMuted),
                        const SizedBox(height: 3),
                        Text(
                          tab.label,
                          style: CallSafeType.caption.copyWith(
                            color: tab.route == currentRoute ? Brand.ledger : Brand.inkMuted,
                            fontWeight: tab.route == currentRoute ? FontWeight.bold : FontWeight.normal,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
