package io.github.li2sno3.shuise

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.pm.PackageManager
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.View
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

/**
 * 水色读数 —— 把单文件 H5 包进 WebView。
 *
 * 关键点：
 * 1. 页面从 assets/www 加载（file:///android_asset/www/index.html），所以完全离线。
 * 2. 用系统文件选择器给 <input type="file"> 供图，从而能调起相机/相册。
 * 3. 允许 file:// 页面里的 canvas 读取本地图片像素（allowUniversalAccessFromFileURLs）。
 * 4. 长按或双指缩放关掉，避免误触；其余交回网页处理。
 */
class MainActivity : Activity() {

    private lateinit var webView: WebView
    private var filePathCallback: ValueCallback<Array<android.net.Uri>>? = null
    private val FILE_REQ = 1001
    private val PERM_REQ = 1002

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = FrameLayout(this)
        root.setBackgroundColor(Color.parseColor("#0b1220"))
        webView = WebView(this)
        root.addView(
            webView,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
            )
        )
        setContentView(root)

        webView.setBackgroundColor(Color.parseColor("#0b1220"))

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true            // localStorage：色标基准与标准曲线存这儿
            databaseEnabled = true
            allowFileAccess = true
            allowContentAccess = true
            @Suppress("DEPRECATION")
            allowFileAccessFromFileURLs = true
            @Suppress("DEPRECATION")
            allowUniversalAccessFromFileURLs = true   // 让 canvas getImageData 不被跨域挡住
            mediaPlaybackRequiresUserGesture = false
            useWideViewPort = true
            loadWithOverviewMode = true
            builtInZoomControls = false
            displayZoomControls = false
            cacheMode = WebSettings.LOAD_DEFAULT
        }

        webView.isLongClickable = false
        webView.setOnLongClickListener { true }

        webView.webViewClient = WebViewClient()
        webView.webChromeClient = object : WebChromeClient() {
            // <input type="file"> → 系统选择器（含相机）
            override fun onShowFileChooser(
                v: WebView?,
                cb: ValueCallback<Array<android.net.Uri>>?,
                params: FileChooserParams?
            ): Boolean {
                filePathCallback?.onReceiveValue(null)
                filePathCallback = cb
                return try {
                    val intent = params?.createIntent() ?: android.content.Intent(
                        android.content.Intent.ACTION_GET_CONTENT
                    ).apply { type = "image/*" }
                    startActivityForResult(intent, FILE_REQ)
                    true
                } catch (e: Exception) {
                    filePathCallback = null
                    false
                }
            }

            override fun onPermissionRequest(request: PermissionRequest?) {
                request?.grant(request.resources)
            }
        }

        // 相机权限（部分机型相册直接给图，不需要；申请一次更稳）
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                != PackageManager.PERMISSION_GRANTED
            ) {
                ActivityCompat.requestPermissions(
                    this, arrayOf(Manifest.permission.CAMERA), PERM_REQ
                )
            }
        }

        webView.loadUrl("file:///android_asset/www/index.html")
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: android.content.Intent?) {
        if (requestCode == FILE_REQ) {
            val cb = filePathCallback ?: return
            filePathCallback = null
            var results: Array<android.net.Uri>? = null
            if (resultCode == RESULT_OK && data != null) {
                data.data?.let { results = arrayOf(it) }
                if (results == null) {
                    data.clipData?.let { clip ->
                        val list = ArrayList<android.net.Uri>()
                        for (i in 0 until clip.itemCount) list.add(clip.getItemAt(i).uri)
                        if (list.isNotEmpty()) results = list.toTypedArray()
                    }
                }
            }
            cb.onReceiveValue(results)
            return
        }
        super.onActivityResult(requestCode, resultCode, data)
    }

    // 返回键：网页内可回退则回退，否则退出
    override fun onBackPressed() {
        if (::webView.isInitialized && webView.canGoBack()) webView.goBack()
        else super.onBackPressed()
    }
}
