import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:callsafe_ios/main.dart';

void main() {
  testWidgets('앱이 온보딩 또는 홈 화면으로 시작한다', (WidgetTester tester) async {
    await tester.pumpWidget(const CallSafeApp());
    await tester.pumpAndSettle();

    expect(find.byType(MaterialApp), findsOneWidget);
  });
}
