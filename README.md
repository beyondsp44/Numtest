# FastAPI + Supabase Number Manager

這是一個建立於 FastAPI 與 Supabase 之上的數字管理系統，支援即時 (Realtime) 數據監控，並可輕鬆部署至 Render。

## 功能特點
- **數據輸入 (/)**: 使用者可輸入數字並存儲至 Supabase。
- **管理後台 (/admin)**: 即時顯示最新數據，若數值 >= 55 則標示為「危險」。
- **即時更新**: 使用 Supabase Realtime 技術，數據寫入後管理頁面自動更新，無需重整。
- **Render 部署**: 內建 `render.yaml`，支援快速部署。

---

## 專案目錄結構
```
/
├── app/
│   ├── main.py        # FastAPI 主程式與 API 路由
│   └── database.py    # Supabase 初始化設定
├── static/
│   ├── index.html     # 使用者輸入頁
│   ├── admin.html     # 管理後台頁 (Realtime)
│   └── style.css      # UI 樣式管理
├── sql/
│   └── init.sql       # Supabase 資料表建置與 Realtime 啟用 SQL
├── requirements.txt   # Python 依賴套件
├── render.yaml        # Render 部署設定檔
└── .env               # 環境變數自定義 (請參考 .env.example)
```

---

## Supabase 設定步驟 (重要)

1. **建立專案**: 在 [Supabase](https://supabase.com/) 建立新專案。
2. **建置資料表**: 前往 SQL Editor，執行 `sql/init.sql` 的內容，這將建立 `numbers` 資料表並**啟用 Realtime**。
3. **獲取 API 金鑰**: 
   - 前往 `Project Settings -> API`。
   - 取得 `Project URL` (SUPABASE_URL)。
   - 取得 `anon public` (SUPABASE_ANON_KEY)。
   - 取得 `service_role` (SUPABASE_SERVICE_ROLE_KEY) - **後端專用，勿外流**。
4. **RLS 建議**: 
   - 目前為了 MVP 簡化，您可以暫時關閉 RLS 或建立允許所有人的 Policy。
   - 正式版本建議啟用 RLS 並設定對應的存取權限。

---

## 本機執行步驟

1. **複製環境變數**:
   ```bash
   cp .env.example .env
   ```
   填入您的 Supabase 金鑰。

2. **安裝依賴**:
   ```bash
   pip install -r requirements.txt
   ```

3. **啟動伺服器**:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   打開瀏覽器訪問 `http://localhost:8000`。

---

## Render 部署步驟

1. **上傳至 GitHub**: 將專案推送至 GitHub 儲存庫。
2. **建立 Render 服務**: 
   - 在 Render 後台點擊 `New +` -> `Blueprint`。
   - 連結 GitHub 儲存庫，Render 會自動讀取 `render.yaml`。
3. **設定環境變數**:
   在 Render 設定中，請手動填入以下變數：
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
4. **部署**: 點擊部署，完成後即可獲取 App 網址。

---

## 設計取捨與建議

### 即時更新方案
本專案採用 **Supabase Realtime** 方案。
- **優點**: 低延遲、效能好、使用者體驗佳。
- **實作方式**: 前端使用 Supabase JS SDK 直接訂閱 `postgres_changes` 事件。後端則負責單純的 API 寫入。

### 安全性提示
- **API Key**: 只有 `ANON_KEY` 暴露於前端用於 Realtime 訂閱，這在 Supabase 架構中是標準做法。`SERVICE_ROLE_KEY` 僅留於 FastAPI 後端環境變數中。
- **管理權限**: 目前 `/admin` 未加入登入保護。正式上線建議使用 Supabase Auth 或 FastAPI OAuth2 進行權限控管。
- **輸入驗證**: 後端使用 Pydantic 進行嚴格的類型檢查 (`int`)，前端則使用 HTML5 內建驗證與 JavaScript 二次檢查。

---

## API 文件 (Swagger)
啟動後可訪問 `/docs` 查看自動生成的 Swagger UI。
- `POST /api/numbers`: 傳送 `{ "value": int }`
- `GET /api/numbers`: 獲取最新 50 筆資料
