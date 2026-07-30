package com.callsafe.app.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Paint
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.callsafe.app.ui.theme.Sem
import kotlin.math.cos
import kotlin.math.sin

/**
 * The signature element: a hand-stamped verification seal, styled after Korean official-document
 * ink stamps (도장) — CallSafe's entire job is stamping a verdict onto something uncertain, so
 * this is the one place the design spends real boldness. Rotated a few degrees off-true and built
 * from concentric rings + radial notches, the way a real stamp reads as "pressed", not printed.
 */
@Composable
fun VerdictStamp(type: Sem, sizeDp: Int = 148) {
    val notchCount = 20

    Canvas(modifier = Modifier.size(sizeDp.dp)) {
        rotate(degrees = -6f) {
            val cx = size.width / 2
            val cy = size.height / 2
            val outerR = size.width / 2 - 4.dp.toPx()
            val innerR = outerR - 10.dp.toPx()
            val dotColor = type.dot

            drawCircle(color = dotColor, radius = outerR, center = Offset(cx, cy), style = Stroke(width = 2.5.dp.toPx()))
            drawCircle(color = dotColor, radius = innerR, center = Offset(cx, cy), style = Stroke(width = 1.4.dp.toPx()))

            for (i in 0 until notchCount) {
                val angle = (i.toFloat() / notchCount) * (2 * Math.PI).toFloat()
                val x1 = cx + cos(angle) * (outerR + 3.dp.toPx())
                val y1 = cy + sin(angle) * (outerR + 3.dp.toPx())
                val x2 = cx + cos(angle) * (outerR - 2.dp.toPx())
                val y2 = cy + sin(angle) * (outerR - 2.dp.toPx())
                drawLine(color = dotColor.copy(alpha = 0.55f), start = Offset(x1, y1), end = Offset(x2, y2), strokeWidth = 1.4.dp.toPx())
            }

            val textSizePx = (sizeDp * 0.24f).sp.toPx()
            val framePaint = Paint().asFrameworkPaint().apply {
                isAntiAlias = true
                textAlign = android.graphics.Paint.Align.CENTER
                color = dotColor.toArgb()
                textSize = textSizePx
                isFakeBoldText = true
                letterSpacing = 0.08f
            }
            drawContext.canvas.nativeCanvas.drawText(type.label, cx, cy + textSizePx * 0.32f, framePaint)
        }
    }
}
