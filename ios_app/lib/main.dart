import 'package:flutter/material.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'data/onboarding_prefs.dart';
import 'models/check_result.dart';
import 'screens/family_screen.dart';
import 'screens/history_screen.dart';
import 'screens/home_screen.dart';
import 'screens/manual_check_screen.dart';
import 'screens/onboarding_screen.dart';
import 'screens/settings_screen.dart';
import 'screens/verdict_screen.dart';
import 'theme/tokens.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await initializeDateFormatting('ko_KR');
  runApp(const CallSafeApp());
}

class CallSafeApp extends StatelessWidget {
  const CallSafeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '콜세이프',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: Brand.paper,
        colorScheme: ColorScheme.fromSeed(seedColor: Brand.ledger, primary: Brand.ledger),
        textTheme: const TextTheme(bodyMedium: CallSafeType.body),
      ),
      initialRoute: '/',
      onGenerateRoute: (settings) {
        switch (settings.name) {
          case '/':
            return MaterialPageRoute(builder: (_) => const _RootRedirect());
          case '/onboarding':
            return MaterialPageRoute(builder: (_) => const OnboardingScreen());
          case '/home':
            return MaterialPageRoute(builder: (_) => const HomeScreen());
          case '/manual-check':
            return MaterialPageRoute(builder: (_) => const ManualCheckScreen());
          case '/verdict':
            return MaterialPageRoute(builder: (_) => VerdictScreen(result: settings.arguments as CheckResult));
          case '/family':
            return MaterialPageRoute(builder: (_) => const FamilyScreen());
          case '/history':
            return MaterialPageRoute(builder: (_) => const HistoryScreen());
          case '/settings':
            return MaterialPageRoute(builder: (_) => const SettingsScreen());
          default:
            return MaterialPageRoute(builder: (_) => const HomeScreen());
        }
      },
    );
  }
}

class _RootRedirect extends StatelessWidget {
  const _RootRedirect();

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<bool>(
      future: OnboardingPrefs.isOnboarded(),
      builder: (context, snapshot) {
        if (!snapshot.hasData) {
          return const Scaffold(backgroundColor: Brand.paper, body: SizedBox.shrink());
        }
        WidgetsBinding.instance.addPostFrameCallback((_) {
          Navigator.of(context).pushReplacementNamed(snapshot.data! ? '/home' : '/onboarding');
        });
        return const Scaffold(backgroundColor: Brand.paper, body: SizedBox.shrink());
      },
    );
  }
}
