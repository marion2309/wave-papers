package com.loopaper.app

import android.app.WallpaperManager
import android.content.ComponentName
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.*
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts
import java.io.File

class MainActivity : ComponentActivity() {
    private lateinit var status: TextView

    private val picker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        uri ?: return@registerForActivityResult
        contentResolver.openInputStream(uri)?.use { i ->
            File(filesDir, "wallpaper.mp4").outputStream().use { o -> i.copyTo(o) }
        }
        status.text = "Video ready ✔  Now set it as wallpaper"
    }

    private fun text(s: String, size: Float, color: Int = Color.WHITE, bold: Boolean = false) =
        TextView(this).apply {
            text = s; textSize = size; setTextColor(color); gravity = Gravity.CENTER
            if (bold) setTypeface(null, Typeface.BOLD)
        }

    private fun button(s: String, onClick: () -> Unit) =
        Button(this).apply { text = s; setOnClickListener { onClick() } }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val bg = Color.rgb(15, 12, 30)

        // Main screen
        status = text("Pick a video to begin", 14f, Color.rgb(170, 160, 210))
        val main = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setBackgroundColor(bg); setPadding(64, 64, 64, 64)
            addView(text("🌀 LOOPAPER", 32f, bold = true))
            addView(status)
            addView(button("Pick video") { picker.launch(arrayOf("video/*")) })
            addView(button("Set as live wallpaper") {
                startActivity(Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER).putExtra(
                    WallpaperManager.EXTRA_LIVE_WALLPAPER_COMPONENT,
                    ComponentName(this@MainActivity, VideoWallpaperService::class.java)))
            })
        }

        // Loading screen overlay: pulsing logo + progress bar
        val logo = text("🌀", 72f)
        val bar = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply { max = 100 }
        val splash = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setBackgroundColor(bg); setPadding(96, 0, 96, 0)
            addView(logo)
            addView(text("LOOPAPER", 34f, bold = true))
            addView(text("Weaving your video into a wallpaper...", 13f, Color.rgb(170, 160, 210)))
            addView(bar)
        }
        logo.animate().scaleX(1.25f).scaleY(1.25f).setDuration(700).withEndAction {
            logo.animate().scaleX(1f).scaleY(1f).setDuration(700).start()
        }.start()
        android.animation.ValueAnimator.ofInt(0, 100).apply {
            duration = 1800
            addUpdateListener { bar.progress = it.animatedValue as Int }
            start()
        }

        setContentView(FrameLayout(this).apply { addView(main); addView(splash) })
        splash.postDelayed({ splash.animate().alpha(0f).setDuration(400).withEndAction { splash.visibility = View.GONE }.start() }, 1900)
    }
}
