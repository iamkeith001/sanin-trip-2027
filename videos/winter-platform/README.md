# 冬日候車室

2027 年 1 月 11 日至 18 日，六個人的山陰、海之京都與山陽之旅。這支出發前的邀請短片長 88 秒，請從 [正式影片](film/冬日候車室.mp4) 開始看。

六人帶八只大箱子，抵達境港後先寄行李。經米子、鳥取往城崎，接著去天橋立、折返鳥取、南下岡山，到倉敷看畫與運河，從岡山飛回桃園。行程依據為本專案 12 月版本的 README.md 與 itinerary.md。砂丘保留寄妥行李、趕上巴士的條件。景色、積雪、車型、餐點和人物都是旅遊意象，未表示已完成行程或已確認預約。

## 編輯素材

- [Blender 場景](冬日候車室.blend) 包含列車、軌道、雪松、橋臺、木桌、鉛筆、明信片和攝影機，時間軸上有 15 個標記。24 fps，第 1 到 2112 格。已封裝十張圖和四條聲軌，預設只開啟完整混音。若需調整聲音，在影片序列編輯器靜音第 1 軌並啟用第 2 到 4 軌，分別是旁白、配樂和音效。片名、字幕、飄雪、茶煙由外部程式合成。
- [時間軸和台詞](source/story.json) 每列依序為起秒、迄秒、素材序號、主標、英文、旁白起秒及台詞。素材 0 是列車，1 到 8 對應旅行日，9 是晚餐。
- [字幕](film/冬日候車室.srt) 供剪輯使用，影片已有繁體中文字幕。修改旁白時請一併更新 sound.py 的分句並重製對應 take。
- audio 內有台灣華語 HsiaoChen 合成旁白、三拍子原創合成配樂與音效分軌，以及實際發聲時間 audio_meta.json。
- art 中的八張日別插畫來自專案 assets/day-illustrations。dawn.png 及 supper.png 為本片新生成的意象圖。
- [分鏡總覽](film/冬日候車室_分鏡.jpg) 取自 MP4。日別行程細節與交通資訊請以旅程文件及出發前公告為準。

## 從場景重新輸出

在本資料夾執行。製作環境使用 Blender 5.2、Python 3.12、FFmpeg，以及 macOS 宋體和 Baskerville。保留 Blender 手動修改時直接從現有場景渲染。只有從零重新建模時才需要先在副本執行 `blender -b -P source/build.py`。下列重算會取代 film 內同名成品。

```sh
export TMPFILM="$(mktemp -d)"
uv venv "$TMPFILM/venv" --python 3.12
source "$TMPFILM/venv/bin/activate"
uv pip install numpy scipy pillow opencv-python-headless
blender -b 冬日候車室.blend --python-exit-code 1 -P source/render.py -- all
python source/finish.py
python source/verify.py
```

既有音軌可離線沿用。重做配樂與字幕時，在合成前執行下方指令。若要重新合成語音，source/speak.py 使用 edge-tts 及網路服務，僅重做缺少的 take。

```sh
python source/sound.py
ffmpeg -y -i audio/mix.wav -af 'loudnorm=I=-14:TP=-1.6:LRA=8' -ar 48000 audio/master.wav
```
