import '../theme/tokens.dart';

class CheckResult {
  const CheckResult({
    required this.subject,
    required this.time,
    required this.type,
    required this.note,
    this.evidence = const [],
  });

  final String subject;
  final String time;
  final Sem type;
  final String note;
  final List<(String, String)> evidence;

  factory CheckResult.fromApi(Map<String, dynamic> json, {String time = '방금'}) {
    final evidenceJson = (json['evidence'] as List?) ?? const [];
    return CheckResult(
      subject: json['subject'] as String? ?? '',
      time: time,
      type: Sem.fromWire(json['type'] as String? ?? 'caution'),
      note: json['note'] as String? ?? '',
      evidence: [
        for (final e in evidenceJson)
          if (e is List && e.length == 2) (e[0].toString(), e[1].toString()),
      ],
    );
  }
}

// Same fixtures as the web/Android demo data so a local run stays comparable.
const demoRecent = [
  CheckResult(subject: '010-9876-5432', time: '어제 오후 3:12', type: Sem.danger, note: '보이스피싱 신고 다수'),
  CheckResult(subject: '1577-1000', time: '오늘 오전 9:45', type: Sem.safe, note: '건강보험공단 공식번호'),
  CheckResult(subject: '010-3333-7777', time: '어제 오전 11:20', type: Sem.caution, note: '확인 진행 중'),
];

const demoHistory = [
  CheckResult(subject: '010-9876-5432', time: '어제 오후 3:12', type: Sem.danger, note: '보이스피싱 신고 다수 접수된 번호'),
  CheckResult(subject: '1577-1000', time: '오늘 오전 9:45', type: Sem.safe, note: '국민건강보험공단 공식번호'),
  CheckResult(subject: '010-3333-7777', time: '2일 전 오후 1:33', type: Sem.caution, note: '이 번호는 아직 확인 중이에요'),
  CheckResult(subject: '112', time: '3일 전 오전 10:02', type: Sem.safe, note: '경찰청 공식번호'),
  CheckResult(subject: '010-5555-8888', time: '4일 전 오후 5:40', type: Sem.danger, note: '금융기관 사칭 신고 32건'),
];
