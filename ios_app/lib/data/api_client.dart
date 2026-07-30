import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/check_result.dart';

/// Talks to the CallSafe backend (see ../../../backend). Defaults to localhost for
/// simulator/dev use — point [baseUrl] at a deployed backend for a real device.
class ApiClient {
  ApiClient({this.baseUrl = 'http://localhost:4000'});

  final String baseUrl;

  Future<CheckResult> checkNumber(String number) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/check-number'),
      headers: {'Content-Type': 'application/json; charset=utf-8'},
      body: jsonEncode({'number': number}),
    );
    return _parse(response);
  }

  Future<CheckResult> analyzeText(String text) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/analyze-text'),
      headers: {'Content-Type': 'application/json; charset=utf-8'},
      body: jsonEncode({'text': text}),
    );
    return _parse(response);
  }

  CheckResult _parse(http.Response response) {
    if (response.statusCode != 200) {
      throw ApiException('서버 응답 오류 (${response.statusCode})');
    }
    final json = jsonDecode(utf8.decode(response.bodyBytes)) as Map<String, dynamic>;
    return CheckResult.fromApi(json);
  }
}

class ApiException implements Exception {
  ApiException(this.message);
  final String message;

  @override
  String toString() => message;
}
