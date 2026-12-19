package com.loopaper.app

import android.media.MediaPlayer
import android.service.wallpaper.WallpaperService
import android.view.SurfaceHolder
import java.io.File

class VideoWallpaperService : WallpaperService() {
    override fun onCreateEngine(): Engine = VideoEngine()

    inner class VideoEngine : Engine() {
        private var player: MediaPlayer? = null

        override fun onSurfaceCreated(holder: SurfaceHolder) {
            super.onSurfaceCreated(holder)
            val file = File(filesDir, "wallpaper.mp4")
            if (!file.exists()) return
            player = MediaPlayer().apply {
                setSurface(holder.surface)
                setDataSource(file.absolutePath)
                isLooping = true
                setVolume(0f, 0f)
                setVideoScalingMode(MediaPlayer.VIDEO_SCALING_MODE_SCALE_TO_FIT_WITH_CROPPING)
                prepare()
                start()
            }
        }

        // Pause when the wallpaper isn't visible to save battery
        override fun onVisibilityChanged(visible: Boolean) {
            player?.let { if (visible) it.start() else it.pause() }
        }

        override fun onSurfaceDestroyed(holder: SurfaceHolder) {
            player?.release(); player = null
            super.onSurfaceDestroyed(holder)
        }
    }
}
