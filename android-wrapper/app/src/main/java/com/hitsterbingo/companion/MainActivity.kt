package com.hitsterbingo.companion

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import androidx.webkit.WebViewAssetLoader
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

class MainActivity : Activity() {
    private lateinit var root: FrameLayout
    private lateinit var bopster: WebView
    private lateinit var bingo: WebView
    private lateinit var tracker: WebView
    private lateinit var gameModeBar: LinearLayout
    private var activeGameMode = "bingo" // bingo | timeline
    private lateinit var toolbar: LinearLayout
    private lateinit var status: TextView
    private lateinit var modeButton: Button
    private var bopsterMode = false
    private var bopsterReady = false
    private val revealHandler = Handler(Looper.getMainLooper())
    private var physicalRevealInProgress = false
    private var physicalRevealReturn: Runnable? = null
    private var documentStartBridgeInstalled = false
    @Volatile private var playbackPending = false
    @Volatile private var nextTrackPending = false
    private var playbackStartPending = false
    private var bingoReady = false
    private var trackerReady = false
    private var pendingSongJson = ""
    private var filePathCallback: ValueCallback<Array<Uri>>? = null
    private lateinit var assetLoader: WebViewAssetLoader

    inner class NativeBridge {
        @JavascriptInterface fun getPlayMode(): String {
            return getSharedPreferences("hitster-bingo", MODE_PRIVATE)
                .getString("play_mode", "digital") ?: "digital"
        }
        @JavascriptInterface fun setPlayMode(mode: String) {
            if (mode == "physical" || mode == "digital") {
                getSharedPreferences("hitster-bingo", MODE_PRIVATE)
                    .edit().putString("play_mode", mode).apply()
            }
        }
        @JavascriptInterface fun requestBopsterReveal() {
            runOnUiThread {
                if (bopsterReady) {
                    if (getSharedPreferences("hitster-bingo", MODE_PRIVATE)
                            .getString("play_mode", "digital") == "physical") {
                        showPhysicalBopsterReveal()
                        revealHandler.postDelayed({
                            if (physicalRevealInProgress && bopsterReady) {
                                bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null)
                            }
                        }, 120)
                    } else {
                        bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null)
                    }
                } else {
                    setStatus("A Bopster még töltődik. Próbáld újra pár másodperc múlva.")
                }
            }
        }
        @JavascriptInterface fun onPlaybackRequested() {
            nextTrackPending = false
            playbackPending = true
        }
        @JavascriptInterface fun onNextTrackRequested() {
            playbackPending = true
            nextTrackPending = true
        }
        @JavascriptInterface fun onPlaybackFailed() {
            playbackPending = false
            nextTrackPending = false
        }
        @JavascriptInterface fun onPlaybackStarted() {
            if (!playbackPending || nextTrackPending) return
            playbackPending = false
            runOnUiThread {
                playbackStartPending = true
                startPendingPlaybackIfReady()
            }
        }
        @JavascriptInterface fun onNextTrackConfirmed() {
            if (!playbackPending || !nextTrackPending) return
            nextTrackPending = false
            playbackPending = false
            runOnUiThread {
                playbackStartPending = true
                startPendingPlaybackIfReady()
            }
        }
        @JavascriptInterface fun onTrackFound(json: String) {
            runOnUiThread {
                pendingSongJson = json
                if (activeGameMode == "timeline" && trackerReady) {
                    tracker.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($json)", null)
                    pendingSongJson = ""
                    setStatus("A Bopster száma átkerült az idővonalas játékba")
                    showTimeline()
                } else if (activeGameMode == "bingo" && bingoReady) {
                    bingo.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($json)", null)
                    pendingSongJson = ""
                    if (physicalRevealInProgress) {
                        setStatus("A Bopster-kártya adatai átkerültek · jelöljétek a fizikai bingólapon")
                    } else {
                        setStatus("Host által felfedett kártyaadatok átvéve · válaszok ellenőrizhetők")
                        showBingo()
                    }
                }
            }
        }
        @JavascriptInterface fun onBridgeStatus(message: String) {
            runOnUiThread { setStatus(message) }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        window.statusBarColor = Color.rgb(13, 13, 24)
        window.navigationBarColor = Color.rgb(13, 13, 24)
        assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        root = FrameLayout(this).apply { setBackgroundColor(Color.rgb(13, 13, 24)) }
        bingo = createWebView(true).apply {
            // Keep the game surface fully opaque while Bopster remains alive underneath for audio.
            setBackgroundColor(Color.rgb(13, 13, 24))
            alpha = 1f
        }
        bopster = createWebView(false)
        tracker = createWebView(true)
        bopster.addJavascriptInterface(NativeBridge(), "AndroidBingoBridge")
        bingo.addJavascriptInterface(NativeBridge(), "AndroidBingoBridge")
        tracker.addJavascriptInterface(NativeBridge(), "AndroidBingoBridge")
        try {
            val bridgeScript = assets.open("bridge-inject.js").bufferedReader().use { it.readText() }
            if (androidx.webkit.WebViewFeature.isFeatureSupported(androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT)) {
                androidx.webkit.WebViewCompat.addDocumentStartJavaScript(
                    bopster,
                    bridgeScript,
                    setOf(
                        "https://bopster.app",
                        "https://www.bopster.app",
                        "https://*.bopster.app",
                        "https://youtube.com",
                        "https://www.youtube.com",
                        "https://*.youtube.com",
                        "https://youtube-nocookie.com",
                        "https://www.youtube-nocookie.com",
                        "https://*.youtube-nocookie.com"
                    )
                )
                documentStartBridgeInstalled = true
            }
        } catch (_: Exception) {
            documentStartBridgeInstalled = false
        }
        root.addView(bopster, FrameLayout.LayoutParams(-1, -1))
        // Bopster stays loaded and controllable for audio, but must not render behind the game.
        bopster.visibility = View.INVISIBLE
        root.addView(bingo, FrameLayout.LayoutParams(-1, -1).apply { bottomMargin = dp(156) })
        root.addView(tracker, FrameLayout.LayoutParams(-1, -1).apply { bottomMargin = dp(156) })
        tracker.visibility = View.GONE

        toolbar = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(10), dp(7), dp(10), dp(7))
            setBackgroundColor(Color.rgb(20, 19, 34))
            elevation = dp(16).toFloat()
        }
        val top = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val brand = TextView(this).apply {
            text = "HITSTER"
            setTextColor(Color.WHITE)
            textSize = 12f
            setTypeface(null, android.graphics.Typeface.BOLD)
        }
        status = TextView(this).apply {
            text = "Bopster Live betöltése…"
            setTextColor(Color.LTGRAY)
            textSize = 10f
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
            gravity = Gravity.CENTER_VERTICAL
        }
        modeButton = Button(this).apply {
            text = "Zene"
            textSize = 11f
            isAllCaps = false
            setOnClickListener { if (bopsterMode) { if (activeGameMode == "timeline") showTimeline() else showBingo() } else showBopster() }
        }
        top.addView(brand, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(42)))
        top.addView(status, LinearLayout.LayoutParams(0, dp(42), 1f).apply { leftMargin = dp(10); rightMargin = dp(5) })
        top.addView(modeButton, LinearLayout.LayoutParams(dp(82), dp(42)))
        toolbar.addView(top)
        gameModeBar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        gameModeBar.addView(actionButton("Bingó") { showBingo() }, weightParams())
        gameModeBar.addView(actionButton("Idővonal") { showTimeline() }, weightParams())
        toolbar.addView(gameModeBar)
        val controls = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        controls.addView(actionButton("▶ Dal indítása") { if (activeGameMode == "timeline") { if (trackerReady) tracker.evaluateJavascript("window.__hbTimelineCanPlay ? window.__hbTimelineCanPlay() : false") { allowed -> if (allowed == "true") bopster.evaluateJavascript("window.AndroidBingoBridge?.onPlaybackRequested?.(); window.__hbPlayCurrentSong && window.__hbPlayCurrentSong({nativeRequestAlreadySent:true})", null) else setStatus("Előbb indítsd el az Idővonalas partit, és töltsd ki a kezdőkártyát.") } else setStatus("Az Idővonal még töltődik.") } else if (bingoReady) bingo.evaluateJavascript("window.__hbCanStartPlayback ? window.__hbCanStartPlayback() : true") { allowed -> if (allowed == "true") bopster.evaluateJavascript("window.__hbPlayCurrentSong && window.__hbPlayCurrentSong()", null) else if (allowed != "false") setStatus("A Bingo ellenőrzése nem adott választ (" + allowed + "). Próbáld újra a játék képernyőjén.") } else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())
        controls.addView(actionButton("Dal felfedése") { if (activeGameMode == "timeline") { if (bopsterReady) bopster.evaluateJavascript("window.__hbRevealCurrentSong && window.__hbRevealCurrentSong()", null) else setStatus("A Bopster még töltődik. Próbáld újra pár másodperc múlva.") } else if (bingoReady) bingo.evaluateJavascript("document.getElementById('revealBtn')?.click()", null) else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())
        controls.addView(actionButton("Következő") { if (activeGameMode == "timeline") bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) else if (bingoReady) bingo.evaluateJavascript("window.__hbCanAdvanceNextTrack ? window.__hbCanAdvanceNextTrack() : true") { allowed -> if (allowed == "true") bopster.evaluateJavascript("window.__hbNextSong && window.__hbNextSong()", null) else if (allowed != "false") setStatus("A Bingo ellenőrzése nem adott választ (" + allowed + "). Próbáld újra a játék képernyőjén.") } else setStatus("A játék még töltődik. Próbáld újra pár másodperc múlva.") }, weightParams())
        toolbar.addView(controls)
        val toolbarParams = FrameLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM)
        root.addView(toolbar, toolbarParams)
        setContentView(root)
        ViewCompat.setOnApplyWindowInsetsListener(root) { view, insets ->
            val bars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }

        // The game UI is served from GitHub Pages so fixes can ship without reinstalling the APK.
        bingo.loadUrl("file:///android_asset/companion/index.html?embed=1&native=1")
        tracker.loadUrl("file:///android_asset/companion/tracker/index.html")
        bopster.loadUrl("https://bopster.app/en/live")

    }

    private fun startPendingPlaybackIfReady() {
        if (!playbackStartPending) return
        if (activeGameMode == "timeline") {
            playbackStartPending = false
            showTimeline()
            setStatus("A zene elindult · idővonalas mód")
            return
        }
        if (!bingoReady) return
        playbackStartPending = false
        showBingo()
        bingo.evaluateJavascript(
            "typeof window.__hbStartTimerAfterPlayback === 'function' ? window.__hbStartTimerAfterPlayback() : false"
        ) { result ->
            if (result != "true") {
                setStatus("A zene elindult, de az időmérő nem indult el. Ellenőrizd, hogy van-e kisorsolt kategória.")
            } else {
                setStatus("A zene elindult · válaszlap és időmérő aktív")
            }
        }
    }

    private fun actionButton(label: String, action: () -> Unit) = Button(this).apply {
        text = label
        textSize = 10f
        isAllCaps = false
        setOnClickListener { action() }
    }

    private fun weightParams() = LinearLayout.LayoutParams(0, dp(42), 1f).apply {
        leftMargin = dp(3); rightMargin = dp(3)
    }

    private fun showPhysicalBopsterReveal() {
        physicalRevealInProgress = true
        bopsterMode = true
        bopster.visibility = View.VISIBLE
        bingo.visibility = View.GONE
        tracker.visibility = View.GONE
        bopster.bringToFront()
        toolbar.bringToFront()
        toolbar.visibility = View.VISIBLE
        toolbar.getChildAt(1).visibility = View.GONE
        toolbar.getChildAt(2).visibility = View.GONE
        modeButton.text = "Játék"
        (toolbar.getChildAt(0) as LinearLayout).getChildAt(0).let { (it as TextView).text = "HITSTER · BOPSTER" }
        setStatus("Bopster-kártya felfedése…")
        physicalRevealReturn?.let { revealHandler.removeCallbacks(it) }
        physicalRevealReturn = Runnable {
            physicalRevealReturn = null
            if (physicalRevealInProgress) showBingo()
        }
        // The reference reveal takes about 6.3 seconds; return after the complete animation.
        revealHandler.postDelayed(physicalRevealReturn!!, 6600)
    }

    private fun showBopster() {
        bopsterMode = true
        bopster.visibility = View.VISIBLE
        bingo.visibility = View.GONE
        tracker.visibility = View.GONE
        toolbar.getChildAt(1).visibility = View.GONE
        toolbar.getChildAt(2).visibility = View.GONE
        modeButton.text = "Játék"
        setStatus("Válassz lejátszási listát a Bopsterben, majd térj vissza a játékhoz.")
    }

    private fun showTimeline() {
        activeGameMode = "timeline"
        bopsterMode = false
        bopster.visibility = View.INVISIBLE
        bingo.visibility = View.GONE
        tracker.visibility = View.VISIBLE
        tracker.bringToFront()
        toolbar.bringToFront()
        toolbar.visibility = View.VISIBLE
        toolbar.getChildAt(1).visibility = View.VISIBLE
        toolbar.getChildAt(2).visibility = View.VISIBLE
        modeButton.text = "Zene"
        toolbar.getChildAt(0).let { (it as LinearLayout).getChildAt(0) }.let { (it as TextView).text = "HITSTER · IDŐVONAL" }
        (toolbar.getChildAt(2) as LinearLayout).getChildAt(0).let { (it as Button).text = "▶ Dal indítása" }
        (toolbar.getChildAt(2) as LinearLayout).getChildAt(1).let { (it as Button).text = "Dal felfedése" }
        setStatus("Idővonalas mód · a Bopster szolgáltatja a zenét")
    }

    private fun chooseBingoMode() {
        AlertDialog.Builder(this)
            .setTitle("Bingó játékmód")
            .setItems(arrayOf("Digitális bingó", "Fizikai bingólap")) { _, which ->
                val selectedMode = if (which == 1) "physical" else "digital"
                if (::bingo.isInitialized && bingoReady) {
                    getSharedPreferences("hitster-bingo", MODE_PRIVATE)
                        .edit().putString("play_mode", selectedMode).apply()
                    bingo.evaluateJavascript(
                        "localStorage.setItem('hitster-play-mode', '$selectedMode'); location.reload();",
                        null
                    )
                    showBingo()
                    setStatus(if (selectedMode == "physical") {
                        "Fizikai bingó · a kártyaadatok automatikusan átkerülnek"
                    } else {
                        "Digitális bingó · válaszellenőrzés és bingótáblák aktívak"
                    })
                } else {
                    setStatus("A Bingo még töltődik. Próbáld újra pár másodperc múlva.")
                }
            }
            .setNegativeButton("Mégse", null)
            .show()
    }

    private fun showBingo() {
        physicalRevealInProgress = false
        physicalRevealReturn?.let { revealHandler.removeCallbacks(it) }
        physicalRevealReturn = null
        activeGameMode = "bingo"
        bopsterMode = false
        // INVISIBLE (not GONE) keeps the Bopster WebView alive for audio and JS bridge calls,
        // while preventing its video Surface from showing through the Bingo interface.
        bopster.visibility = View.INVISIBLE
        bingo.visibility = View.VISIBLE
        tracker.visibility = View.GONE
        bingo.bringToFront()
        toolbar.bringToFront()
        toolbar.visibility = View.VISIBLE
        toolbar.getChildAt(1).visibility = View.VISIBLE
        // Restore Play, Reveal and Next after the Bopster view hid this row.
        toolbar.getChildAt(2).visibility = View.VISIBLE
        modeButton.text = "Zene"
        toolbar.getChildAt(0).let { (it as LinearLayout).getChildAt(0) }.let { (it as TextView).text = "HITSTER · BINGO" }
        (toolbar.getChildAt(2) as LinearLayout).getChildAt(0).let { (it as Button).text = "▶ Dal + időmérő" }
        (toolbar.getChildAt(2) as LinearLayout).getChildAt(1).let { (it as Button).text = "Kör lezárása + felfedés" }
    }

    private fun setStatus(message: String) {
        if (::status.isInitialized) status.text = message
    }

    private fun createWebView(isLocal: Boolean): WebView = WebView(this).apply {
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.databaseEnabled = true
        settings.mediaPlaybackRequiresUserGesture = false
        settings.javaScriptCanOpenWindowsAutomatically = false
        settings.setSupportMultipleWindows(false)
        settings.allowFileAccess = isLocal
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
        }
        webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest) =
                if (isLocal) assetLoader.shouldInterceptRequest(request.url) else null
            override fun onPageFinished(view: WebView, url: String) {
                if (isLocal && url.startsWith("file:///android_asset/companion/tracker/index.html")) {
                    trackerReady = true
                    if (pendingSongJson.isNotBlank() && activeGameMode == "timeline") {
                        tracker.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($pendingSongJson)", null)
                        pendingSongJson = ""
                    }
                } else if (isLocal && url.startsWith("file:///android_asset/companion/index.html")) {
                    bingoReady = true
                    if (playbackStartPending) startPendingPlaybackIfReady()
                    if (pendingSongJson.isNotBlank() && activeGameMode == "bingo") {
                        bingo.evaluateJavascript("window.__hbApplyNativeSong && window.__hbApplyNativeSong($pendingSongJson)", null)
                        pendingSongJson = ""
                    }
                } else if (!isLocal && (url.startsWith("https://bopster.app/") || url.startsWith("https://www.bopster.app/"))) {
                    if (!documentStartBridgeInstalled) {
                        val js = assets.open("bridge-inject.js").bufferedReader().use { it.readText() }
                        evaluateJavascript(js, null)
                    }
                    bopsterReady = true
                    setStatus("Bopster Live csatlakoztatva")
                }
            }
        }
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
        if (bopsterMode) { if (activeGameMode == "timeline") showTimeline() else showBingo() }
        else if (activeGameMode == "timeline" && ::tracker.isInitialized && tracker.canGoBack()) tracker.goBack()
        else if (::bingo.isInitialized && bingo.canGoBack()) bingo.goBack()
        else super.onBackPressed()
    }

    override fun onDestroy() {
        if (::bopster.isInitialized) bopster.destroy()
        if (::bingo.isInitialized) bingo.destroy()
        if (::tracker.isInitialized) tracker.destroy()
        super.onDestroy()
    }
}
