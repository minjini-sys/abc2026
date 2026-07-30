import 'package:flutter/material.dart';
import '../data/api_client.dart';
import '../theme/tokens.dart';
import '../widgets/shared.dart';

/// iOS's manual-check flow — this is the primary interaction on iOS (see onboarding
/// screen 2/3): no background listener can hand us this text automatically, so the
/// user pastes/types it in and we call the real backend (../../backend).
class ManualCheckScreen extends StatefulWidget {
  const ManualCheckScreen({super.key});

  @override
  State<ManualCheckScreen> createState() => _ManualCheckScreenState();
}

class _ManualCheckScreenState extends State<ManualCheckScreen> {
  final _controller = TextEditingController();
  final _api = ApiClient();
  bool _loading = false;
  String? _error;

  static final _phoneOnly = RegExp(r'^[\d\-\s]{7,}$');

  Future<void> _submit() async {
    final input = _controller.text.trim();
    if (input.isEmpty) return;

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final result = _phoneOnly.hasMatch(input) ? await _api.checkNumber(input) : await _api.analyzeText(input);
      if (!mounted) return;
      Navigator.of(context).pushReplacementNamed('/verdict', arguments: result);
    } catch (e) {
      setState(() {
        _error = '서버에 연결할 수 없어요. 백엔드가 켜져 있는지 확인해주세요.\n($e)';
      });
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Brand.paper,
      appBar: AppBar(
        backgroundColor: Brand.paper,
        elevation: 0,
        title: const Text('직접 확인하기', style: CallSafeType.emphasis),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('전화번호나 문자 내용을 붙여넣어 주세요', style: CallSafeType.body),
            const SizedBox(height: 14),
            Container(
              decoration: BoxDecoration(color: Brand.card, borderRadius: BorderRadius.circular(16), border: Border.all(color: Brand.line)),
              child: TextField(
                controller: _controller,
                maxLines: 6,
                minLines: 3,
                style: CallSafeType.body,
                decoration: const InputDecoration(
                  border: InputBorder.none,
                  contentPadding: EdgeInsets.all(16),
                  hintText: '예: 010-1234-5678\n또는 문자 내용 전체',
                ),
              ),
            ),
            const SizedBox(height: 18),
            if (_error != null) ...[
              Text(_error!, style: CallSafeType.subcopy.copyWith(color: Sem.danger.text)),
              const SizedBox(height: 12),
            ],
            _loading
                ? const Center(child: CircularProgressIndicator(color: Brand.ledger))
                : CallSafeButton(label: '확인하기', icon: Icons.search, onTap: _submit),
          ],
        ),
      ),
    );
  }
}
