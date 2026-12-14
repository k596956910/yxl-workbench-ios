import SwiftUI
import WebKit

/* 银响力工作台 · iOS 原生壳
 * 本质是一个全屏 WKWebView，加载 syzkjgs.com。
 * 功能全在网页里，所以发版=改网页，手机打开就是新版，壳不用重装。
 *
 * 为什么不用 PWA：局域网 auto 跳到另一个网址会被踢回 Safari、冒出浏览器按钮；
 * 原生壳里跳任何网址都没有地址栏/工具栏，且能信任局域网自签证书。
 */

// 默认首页。局域网 auto 会自己跳到 192.168.x.x:3443，壳里已信任自签证书。
private let HOME_URL = "https://syzkjgs.com/m"

@main
struct YXLWorkbenchApp: App {
    var body: some Scene {
        WindowGroup {
            WebView()
                .ignoresSafeArea()
        }
    }
}

struct WebView: UIViewRepresentable {
    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()          // cookie 持久化，登录一次长期有效
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []

        let web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = context.coordinator
        web.allowsBackForwardNavigationGestures = true // 左边缘右滑 = 返回上一页
        web.scrollView.bounces = false
        web.scrollView.refreshControl = UIRefreshControl()
        web.scrollView.refreshControl?.addTarget(
            context.coordinator,
            action: #selector(Coordinator.refresh(_:)),
            for: .valueChanged
        )
        context.coordinator.web = web

        if let url = URL(string: HOME_URL) {
            web.load(URLRequest(url: url, cachePolicy: .useProtocolCachePolicy, timeoutInterval: 30))
        }
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    func makeCoordinator() -> Coordinator { Coordinator() }

    final class Coordinator: NSObject, WKNavigationDelegate {
        weak var web: WKWebView?

        @objc func refresh(_ ctl: UIRefreshControl) {
            web?.reload()
            // reload 完成后在 didFinish 里结束刷新动画
        }

        /* 局域网 https 用的是自签证书（CN=yxl-workbench），不信任就白屏。
         * 只对我们自己的连接放行：syzkjgs.com 或局域网 IP，其他一律按默认处理。 */
        func webView(_ webView: WKWebView,
                     didReceive challenge: URLAuthenticationChallenge,
                     completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
            guard challenge.protectionSpace.authenticationMethod == NSURLAuthenticationMethodServerTrust,
                  let trust = challenge.protectionSpace.serverTrust else {
                completionHandler(.performDefaultHandling, nil)
                return
            }
            let host = challenge.protectionSpace.host
            let isLanIP = host.test("^[0-9]+\\.[0-9]+\\.[0-9]+\\.[0-9]+$")  // 局域网 IP
            let ours = host == "syzkjgs.com" ||
                       host.hasSuffix(".syzkjgs.com") ||
                       isLanIP
            if ours {
                completionHandler(.useCredential, URLCredential(trust: trust))
            } else {
                completionHandler(.performDefaultHandling, nil)
            }
        }

        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
            webView.scrollView.refreshControl?.endRefreshing()
        }

        func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
            webView.scrollView.refreshControl?.endRefreshing()
        }

        /* 摄像头只在 https 下可用（京东清点扫码）。系统权限弹窗由 WKWebView 自动处理，
         * 只需在 Info.plist 里写 NSCameraUsageDescription（见 project.yml）。 */
    }
}

// 给 String 加个正则判断的小工具（Swift 没有内置 /regex/.test 写法，这里手写一个）
private extension String {
    func test(_ pattern: String) -> Bool {
        return range(of: pattern, options: .regularExpression) != nil
    }
}
