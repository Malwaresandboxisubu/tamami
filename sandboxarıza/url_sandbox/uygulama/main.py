import threading

from .gui import SandboxGUI
from .analyzer import analyze_url, calculate_risk_score
from .sandbox_runner import run_url_in_sandbox
from .database import init_db, insert_analysis, insert_sandbox_result


from yapay_zeka.ai_risk_analyzer import ai_risk_analyze


def start_analysis(gui: SandboxGUI, start_url: str):
    gui.clear_results()
    gui.status_var.set("Analiz çalışıyor...")

    try:
        # 1️⃣ STATİK ANALİZ
        gui.append_result(f"[+] Statik analiz başlatıldı: {start_url}")

        static_result = analyze_url(start_url)

        gui.append_result(
            f"Script sayısı: {static_result['script_count']}\n"
            f"Şüpheli kelimeler: {static_result['suspicious_keywords']}\n"
        )

        static_risk = calculate_risk_score(static_result)

        gui.append_result("---- Statik Risk Değerlendirmesi ----")
        gui.append_result(f"Risk Skoru: {static_risk['risk_score']} / 10")
        for reason in static_risk["reasons"]:
            gui.append_result(f" - {reason}")

        # 2️⃣ SANDBOX
        scan_mode = gui.get_scan_mode()
        gui.append_result(f"\n[>] Sandbox modu: {scan_mode}")

        sandbox_data = None

        if scan_mode == "connected":
            gui.append_result("[>] Bağlantılı sandbox çalıştırılıyor...")

            sandbox_result = run_url_in_sandbox(start_url, mode="connected")

            if sandbox_result["success"]:
                sandbox_data = sandbox_result["data"]

                gui.append_result("---- Sandbox Sonuçları ----")
                gui.append_result(f"HTTP Durumu: {sandbox_data.get('http_status')}")
                gui.append_result(f"Redirect Sayısı: {sandbox_data.get('redirect_count')}")
                gui.append_result(f"Content-Type: {sandbox_data.get('content_type')}")
                gui.append_result(
                    f"İçerik Hash (SHA256): {sandbox_data.get('content_hash')}"
                )
            else:
                gui.append_result("---- Sandbox Hatası ----")
                gui.append_result(sandbox_result["error"])
        else:
            gui.append_result("[i] Güvenli modda sandbox atlandı")

        # 3️⃣ AI RİSK ANALİZİ
        ai_result = ai_risk_analyze(static_result, sandbox_data)

        gui.append_result("\n---- AI Risk Analizi ----")
        gui.append_result(f"AI Risk Seviyesi: {ai_result['ai_risk_level']}")
        gui.append_result(f"AI Skoru: {ai_result['ai_score']} / 10")
        for reason in ai_result["ai_reasons"]:
            gui.append_result(f" - {reason}")

        # 4️⃣ VERİTABANINA KAYIT ✅
        analysis_id = insert_analysis(
            url=start_url,
            scan_mode=scan_mode,
            static_risk=static_risk["risk_score"],
            ai_risk=ai_result["ai_score"],
            ai_level=ai_result["ai_risk_level"]
        )

        if sandbox_data:
            insert_sandbox_result(
                analysis_id,
                sandbox_data.get("http_status"),
                sandbox_data.get("redirect_count"),
                sandbox_data.get("content_type"),
                sandbox_data.get("content_hash"),
                sandbox_data.get("error")
            )

        gui.status_var.set("Analiz tamamlandı")

    except Exception as e:
        gui.status_var.set("Hata oluştu")
        gui.append_result(f"[!] Hata: {e}")


def on_start_clicked(gui: SandboxGUI, url: str):
    thread = threading.Thread(
        target=start_analysis,
        args=(gui, url),
        daemon=True
    )
    thread.start()


def main():
    init_db()  # ✅ DB UYGULAMA BAŞINDA OLUŞUR

    gui = SandboxGUI(
        on_start_callback=lambda url: on_start_clicked(gui, url)
    )
    gui.run()


if __name__ == "__main__":
    main()
