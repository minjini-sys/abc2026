package com.callsafe.app.data

import com.callsafe.app.ui.theme.Sem

data class CheckResult(
    val num: String,
    val time: String,
    val type: Sem,
    val note: String,
    // Populated for real backend responses; empty for the local demo fixtures below, which fall
    // back to VerdictScreen's type-based preset evidence instead.
    val evidence: List<Pair<String, String>> = emptyList(),
)

// Demo data standing in for the backend until it exists — same fixtures as
// the web frontend (Home.tsx / History.tsx) so the two stay comparable.
val DEMO_RECENT = listOf(
    CheckResult("010-9876-5432", "어제 오후 3:12", Sem.Danger, "보이스피싱 신고 다수"),
    CheckResult("1588-0082", "오늘 오전 9:45", Sem.Safe, "건강보험공단 공식번호"),
    CheckResult("010-3333-7777", "어제 오전 11:20", Sem.Caution, "확인 진행 중"),
)

val DEMO_HISTORY = listOf(
    CheckResult("010-9876-5432", "어제 오후 3:12", Sem.Danger, "보이스피싱 신고 다수 접수된 번호"),
    CheckResult("1588-0082", "오늘 오전 9:45", Sem.Safe, "국민건강보험공단 공식번호"),
    CheckResult("010-3333-7777", "2일 전 오후 1:33", Sem.Caution, "이 번호는 아직 확인 중이에요"),
    CheckResult("02-735-6300", "3일 전 오전 10:02", Sem.Safe, "서울시청 공식번호"),
    CheckResult("010-5555-8888", "4일 전 오후 5:40", Sem.Danger, "금융기관 사칭 신고 32건"),
    CheckResult("080-999-1234", "5일 전 오전 11:15", Sem.Safe, "고객센터 공식번호 확인됨"),
)
