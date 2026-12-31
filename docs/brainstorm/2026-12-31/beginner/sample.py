"""Which words of an official N2 paper have a page: the sample of 2018 on jlpt.jp, N2V.pdf."""

from common import world
from lists import Dictionary

ASKED = (
    "貴重 怪しい 容姿 伴う 願望 招く 保証 催し 硬貨 製造 提供 ぐったり ショック "
    "邪魔 なだらか 活発 割り込む 愉快 やむを得ない 息抜き 常に 延長 錆びる 目上 "
    "大げさ 反省 運 面白い 仕方がない 休む いつも"
)
KEY_WORDS_READ = (
    "スポーツ 楽しい ルール 勝敗 競う 価値 暖房 節電 徹底 工夫 増加 無駄 目標 "
    "達成 集中 望む 近づく 目の前 割引 定期 購入 予約 新商品 特別 日記 構成 "
    "主体的 行動 訪れる 条件 個性 発揮 錯覚 違和感 目立つ 真似 話し言葉 書き言葉 "
    "誤解 配慮 推測 説明 旅行 顧客 目的 満足 価値観 多様化 公立 図書館 利用者 "
    "予算 税金 存在意義 書店 希望 種類 低下 アイデア 感動 記憶 過去 周囲 思い出 "
    "ビュッフェ 料金 制限時間 窓際 追加"
)

w = world()
ranking, pages = w.ranking, w.pages.by_word
dictionary = Dictionary(ranking.frequency)
words = [i for i in ranking.order if i not in ranking.grammar and i in ranking.teachable]
place = {item: n for n, item in enumerate(words, 1)}
for name, words_there in (("asked", ASKED), ("in the texts", KEY_WORDS_READ)):
    listed = words_there.split()
    found = {word: dictionary.find(word, None) for word in listed}
    without = [word for word, item in found.items() if item not in pages]
    print(name, len(listed), "with a page", len(listed) - len(without))
    print("  without, and their place in the order:", {x: place.get(found[x]) for x in without})
