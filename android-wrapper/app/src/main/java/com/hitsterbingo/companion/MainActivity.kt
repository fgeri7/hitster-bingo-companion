package com.hitsterbingo.companion

import android.Manifest
import android.content.Intent
import android.net.Uri
import android.app.Activity
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.ValueCallback
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.webkit.WebViewAssetLoader

class MainActivity : Activity() {
    private lateinit var bopster: WebView
    private lateinit var bingo: WebView
    private lateinit var panel: LinearLayout
    private lateinit var status: TextView
    private lateinit var assetLoader: WebViewAssetLoader
    private var expanded = true
    private var bopsterReady = false
    private var bingoReady = false
    private var currentPlaylistJson = "[]"
    private var pendingSongJson = ""
    private var filePathCallback: ValueCallback<Array<Uri>>? = null

    inner class NativeBridge {
        @JavascriptInterface fun onPlaylistUpdate(json: String) {
            runOnUiThread {
                currentPlaylistJson = json
                if (::bopster.isInitialized && bopsterReady) bopster.evaluateJavascript("window.__hbSetPlaylist && window.__hbSetPlaylist($json)", null)
                updateStatus("Bopster-lista szinkronizálva")
            }
        }
        @JavascriptInterface fun onTrackFound(json: String) {
            runOnUiThread {
                pendingSongJson = json
                if (::bingo.isInitialized && bingoReady) {
                    bingo.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($json)", null)
                    pendingSongJson = ""
                    updateStatus("Dal felismerve – adatok átadva a Bingónak")
                    expandPanel()
                }
            }
        }
        @JavascriptInterface fun onBridgeStatus(message: String) {
            runOnUiThread { updateStatus(message) }
        }
        @JavascriptInterface fun revealBopster() {
            runOnUiThread { if (::bopster.isInitialized) bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null) }
        }
        @JavascriptInterface fun nextBopsterSong() {
            runOnUiThread { if (::bopster.isInitialized) bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) }
        }
        @JavascriptInterface fun playBopsterSong() {
            runOnUiThread { if (::bopster.isInitialized) bopster.evaluateJavascript("window.__hbPlayCurrentSong && window.__hbPlayCurrentSong()", null) }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        window.statusBarColor = Color.rgb(13, 13, 24)
        window.navigationBarColor = Color.BLACK
        assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        val root = FrameLayout(this)
        bopster = createWebView(false)
        bopster.addJavascriptInterface(NativeBridge(), "AndroidBingoBridge")
        root.addView(bopster, FrameLayout.LayoutParams(-1, -1))

        panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            background = GradientDrawable().apply {
                setColor(Color.rgb(16, 16, 24))
                setStroke(dp(1), Color.rgb(120, 103, 187))
                cornerRadii = floatArrayOf(dp(18).toFloat(),dp(18).toFloat(),dp(18).toFloat(),dp(18).toFloat(),0f,0f,0f,0f)
            }
            elevation = dp(18).toFloat()
        }
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(12), 0, dp(10), 0)
            setBackgroundColor(Color.rgb(34, 29, 57))
            isClickable = true
            isFocusable = true
            setOnClickListener { if (expanded) collapsePanel() else expandPanel() }
        }
        val title = TextView(this).apply {
            text = "HITSTER BINGO"
            setTextColor(Color.WHITE)
            textSize = 12f
            setTypeface(null, android.graphics.Typeface.BOLD)
        }
        status = TextView(this).apply {
            text = "Bopster Live kapcsolat indul…"
            setTextColor(Color.LTGRAY)
            textSize = 10f
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
            gravity = Gravity.CENTER_VERTICAL
        }
        val toggle = Button(this).apply {
            text = "Bingo"
            textSize = 12f
            minWidth = dp(76)
            isAllCaps = false
            setOnClickListener { if (expanded) collapsePanel() else expandPanel() }
        }
        bar.addView(title, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, -1))
        bar.addView(status, LinearLayout.LayoutParams(0, -1, 1f).apply { leftMargin = dp(10); rightMargin = dp(6) })
        bar.addView(toggle, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(38)))
        panel.isClickable = true
        panel.isFocusable = true
        panel.addView(bar, LinearLayout.LayoutParams(-1, dp(56)))

        bingo = createWebView(true)
        bingo.addJavascriptInterface(NativeBridge(), "AndroidBingoBridge")
        panel.addView(bingo, LinearLayout.LayoutParams(-1, 0, 1f))
        val panelHeight = (resources.displayMetrics.heightPixels * 0.48f).toInt()
        root.addView(panel, FrameLayout.LayoutParams(-1, panelHeight, Gravity.BOTTOM))
        setContentView(root)
        panel.bringToFront()
        collapsePanel()

        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED)
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.CAMERA), 71)

        bingo.loadUrl("https://appassets.androidplatform.net/assets/companion/index.html?embed=1&native=1")
        bopster.loadUrl("https://bopster.app/en/live")
    }

    private fun createWebView(isLocal: Boolean): WebView = WebView(this).apply {
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.databaseEnabled = true
        settings.mediaPlaybackRequiresUserGesture = true
        settings.javaScriptCanOpenWindowsAutomatically = false
        settings.setSupportMultipleWindows(false)
        settings.allowFileAccess = false
        settings.allowContentAccess = false
        settings.mixedContentMode = android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW
        android.webkit.CookieManager.getInstance().setAcceptCookie(true)
        android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(this, true)
        webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>, params: WebChromeClient.FileChooserParams): Boolean {
                filePathCallback?.onReceiveValue(null)
                filePathCallback = callback
                val intent = Intent(Intent.ACTION_GET_CONTENT).apply {
                    addCategory(Intent.CATEGORY_OPENABLE)
                    type = params.acceptTypes.firstOrNull { it.contains("/") } ?: "*/*"
                }
                return try {
                    this@MainActivity.startActivityForResult(Intent.createChooser(intent, "Fájl kiválasztása"), 72)
                    true
                } catch (_: Exception) {
                    filePathCallback = null
                    false
                }
            }
            override fun onPermissionRequest(request: PermissionRequest) {
                val camera = request.resources.contains(PermissionRequest.RESOURCE_VIDEO_CAPTURE)
                if (camera && ContextCompat.checkSelfPermission(this@MainActivity, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED)
                    runOnUiThread { request.grant(arrayOf(PermissionRequest.RESOURCE_VIDEO_CAPTURE)) }
                else runOnUiThread { request.deny() }
            }
        }
        webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest) =
                if (isLocal) assetLoader.shouldInterceptRequest(request.url) else null
            override fun onPageFinished(view: WebView, url: String) {
                if (isLocal && url.startsWith("https://appassets.androidplatform.net/")) {
                    bingoReady = true
                    if (pendingSongJson.isNotBlank()) {
                        bingo.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($pendingSongJson)", null)
                        pendingSongJson = ""
                    }
                } else if (!isLocal && (url.startsWith("https://bopster.app/") || url.startsWith("https://www.bopster.app/"))) {
                    val js = assets.open("bridge-inject.js").bufferedReader().use { it.readText() }
                    evaluateJavascript(js, null)
                    bopsterReady = true
                    evaluateJavascript("window.__hbSetPlaylist && window.__hbSetPlaylist($currentPlaylistJson)", null)
                }
            }
        }
    }

    private fun updateStatus(message: String) { if (::status.isInitialized) status.text = message }
    private fun expandPanel() {
        expanded = true
        bingo.visibility = View.VISIBLE
        panel.layoutParams = (panel.layoutParams as FrameLayout.LayoutParams).apply {
            height = (resources.displayMetrics.heightPixels * 0.48f).toInt()
        }
        (panel.getChildAt(0) as? LinearLayout)?.let { (it.getChildAt(2) as? Button)?.text = "Lehajtás" }
    }
    private fun collapsePanel() {
        expanded = false
        bingo.visibility = View.GONE
        panel.layoutParams = (panel.layoutParams as FrameLayout.LayoutParams).apply { height = dp(56) }
        (panel.getChildAt(0) as? LinearLayout)?.let { (it.getChildAt(2) as? Button)?.text = "Bingo" }
    }
    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()

    @Deprecated("Deprecated in Android")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == 72) {
            val result = if (resultCode == RESULT_OK && data?.data != null) arrayOf(data.data!!) else null
            filePathCallback?.onReceiveValue(result)
            filePathCallback = null
            return
        }
        super.onActivityResult(requestCode, resultCode, data)
    }

    override fun onBackPressed() {
        if (::bopster.isInitialized && bopster.canGoBack()) bopster.goBack() else super.onBackPressed()
    }
    override fun onDestroy() {
        if (::bopster.isInitialized) bopster.destroy()
        if (::bingo.isInitialized) bingo.destroy()
        super.onDestroy()
    }
}
