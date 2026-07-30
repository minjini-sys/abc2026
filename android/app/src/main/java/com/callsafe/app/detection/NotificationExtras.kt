package com.callsafe.app.detection

// Intent extra keys shared between the background detectors (CallScreeningService,
// SmsReceiver, ScreenshotWatcherService) and MainActivity, which reads them on launch
// to route straight to the right screen.
const val EXTRA_INCOMING_NUMBER = "com.callsafe.app.EXTRA_INCOMING_NUMBER"
const val EXTRA_VERDICT_NUMBER = "com.callsafe.app.EXTRA_VERDICT_NUMBER"
const val EXTRA_VERDICT_NOTE = "com.callsafe.app.EXTRA_VERDICT_NOTE"
const val EXTRA_VERDICT_SEM = "com.callsafe.app.EXTRA_VERDICT_SEM" // Sem.name
