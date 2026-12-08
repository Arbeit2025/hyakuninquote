# -*- coding: utf-8 -*-
"""hyakuninquote - 小倉百人一首 全100首を引用・検索できるツール。

データ出典: 小倉百人一首（藤原定家撰）の定番本文。
本文は古典作品でパブリックドメイン。収録にあたっては
Hyakunin Isshu – Complete Poem List (hyakuninisshu.com) の
一覧（歌・歌人・読み）と照合した。
読みは歴史的仮名遣いで収録している。
"""
import random

from flask import Flask, jsonify, redirect, render_template_string, request, url_for

app = Flask(__name__)

# 各首: {"n": 番号, "poet": 歌人, "upper": 上の句, "lower": 下の句,
#        "upper_reading": 上の句の読み, "lower_reading": 下の句の読み}
POEMS = [
    {"n": 1, "poet": "天智天皇", "upper": "秋の田の かりほの庵の 苫をあらみ", "lower": "わが衣手は 露にぬれつつ", "upper_reading": "あきのたの かりほのいほの とまをあらみ", "lower_reading": "わがころもでは つゆにぬれつつ"},
    {"n": 2, "poet": "持統天皇", "upper": "春過ぎて 夏来にけらし 白妙の", "lower": "衣ほすてふ 天の香具山", "upper_reading": "はるすぎて なつきにけらし しろたへの", "lower_reading": "ころもほすてふ あまのかぐやま"},
    {"n": 3, "poet": "柿本人麻呂", "upper": "あしびきの 山鳥の尾の しだり尾の", "lower": "ながながし夜を ひとりかも寝む", "upper_reading": "あしびきの やまどりのをの しだりをの", "lower_reading": "ながながしよを ひとりかもねむ"},
    {"n": 4, "poet": "山部赤人", "upper": "田子の浦に うち出でてみれば 白妙の", "lower": "富士の高嶺に 雪は降りつつ", "upper_reading": "たごのうらに うちいでてみれば しろたへの", "lower_reading": "ふじのたかねに ゆきはふりつつ"},
    {"n": 5, "poet": "猿丸大夫", "upper": "奥山に 紅葉踏み分け 鳴く鹿の", "lower": "声聞く時ぞ 秋はかなしき", "upper_reading": "おくやまに もみぢふみわけ なくしかの", "lower_reading": "こゑきくときぞ あきはかなしき"},
    {"n": 6, "poet": "中納言家持", "upper": "かささぎの 渡せる橋に おく霜の", "lower": "白きを見れば 夜ぞふけにける", "upper_reading": "かささぎの わたせるはしに おくしもの", "lower_reading": "しろきをみれば よぞふけにける"},
    {"n": 7, "poet": "安倍仲麻呂", "upper": "天の原 ふりさけ見れば 春日なる", "lower": "三笠の山に 出でし月かも", "upper_reading": "あまのはら ふりさけみれば かすがなる", "lower_reading": "みかさのやまに いでしつきかも"},
    {"n": 8, "poet": "喜撰法師", "upper": "わが庵は 都の辰巳 しかぞすむ", "lower": "世をうぢ山と 人はいふなり", "upper_reading": "わがいほは みやこのたつみ しかぞすむ", "lower_reading": "よをうぢやまと ひとはいふなり"},
    {"n": 9, "poet": "小野小町", "upper": "花の色は うつりにけりな いたづらに", "lower": "わが身よにふる ながめせしまに", "upper_reading": "はなのいろは うつりにけりな いたづらに", "lower_reading": "わがみよにふる ながめせしまに"},
    {"n": 10, "poet": "蝉丸", "upper": "これやこの 行くも帰るも わかれては", "lower": "しるもしらぬも 逢坂の関", "upper_reading": "これやこの ゆくもかへるも わかれては", "lower_reading": "しるもしらぬも あふさかのせき"},
    {"n": 11, "poet": "参議篁", "upper": "わたの原 八十島かけて 漕ぎ出でぬと", "lower": "人にはつげよ あまのつり舟", "upper_reading": "わたのはら やそしまかけて こぎいでぬと", "lower_reading": "ひとにはつげよ あまのつりぶね"},
    {"n": 12, "poet": "僧正遍昭", "upper": "天つ風 雲のかよひ路 吹きとぢよ", "lower": "をとめの姿 しばしとどめむ", "upper_reading": "あまつかぜ くものかよひぢ ふきとぢよ", "lower_reading": "をとめのすがた しばしとどめむ"},
    {"n": 13, "poet": "陽成院", "upper": "筑波嶺の 峰より落つる みなの川", "lower": "こひぞつもりて 淵となりぬる", "upper_reading": "つくばねの みねよりおつる みなのがは", "lower_reading": "こひぞつもりて ふちとなりぬる"},
    {"n": 14, "poet": "河原左大臣", "upper": "陸奥の しのぶもぢずり 誰ゆゑに", "lower": "乱れそめにし 我ならなくに", "upper_reading": "みちのくの しのぶもぢずり たれゆゑに", "lower_reading": "みだれそめにし われならなくに"},
    {"n": 15, "poet": "光孝天皇", "upper": "君がため 春の野に出でて 若菜つむ", "lower": "わが衣手に 雪は降りつつ", "upper_reading": "きみがため はるののにいでて わかなつむ", "lower_reading": "わがころもでに ゆきはふりつつ"},
    {"n": 16, "poet": "中納言行平", "upper": "立ち別れ いなばの山の 峰に生ふる", "lower": "まつとし聞かば 今帰りこむ", "upper_reading": "たちわかれ いなばのやまの みねにおふる", "lower_reading": "まつとしきかば いまかへりこむ"},
    {"n": 17, "poet": "在原業平朝臣", "upper": "ちはやぶる 神代もきかず 竜田川", "lower": "からくれなゐに 水くくるとは", "upper_reading": "ちはやぶる かみよもきかず たつたがは", "lower_reading": "からくれなゐに みづくくるとは"},
    {"n": 18, "poet": "藤原敏行朝臣", "upper": "住の江の 岸による波 よるさへや", "lower": "夢のかよひ路 人目よくらむ", "upper_reading": "すみのえの きしによるなみ よるさへや", "lower_reading": "ゆめのかよひぢ ひとめよくらむ"},
    {"n": 19, "poet": "伊勢", "upper": "難波潟 みじかき葦の ふしのまも", "lower": "逢はでこの世を 過ぐしてよとや", "upper_reading": "なにはがた みじかきあしの ふしのまも", "lower_reading": "あはでこのよを すぐしてよとや"},
    {"n": 20, "poet": "元良親王", "upper": "わびぬれば いまはたおなじ 難波なる", "lower": "みをつくしても 逢はむとぞ思ふ", "upper_reading": "わびぬれば いまはたおなじ なにはなる", "lower_reading": "みをつくしても あはむとぞおもふ"},
    {"n": 21, "poet": "素性法師", "upper": "今こむと いひしばかりに 長月の", "lower": "有明の月を 待ち出でつるかな", "upper_reading": "いまこむと いひしばかりに ながつきの", "lower_reading": "ありあけのつきを まちいでつるかな"},
    {"n": 22, "poet": "文屋康秀", "upper": "吹くからに 秋の草木の しをるれば", "lower": "むべ山風を 嵐といふらむ", "upper_reading": "ふくからに あきのくさきの しをるれば", "lower_reading": "むべやまかぜを あらしといふらむ"},
    {"n": 23, "poet": "大江千里", "upper": "月みれば ちぢにものこそ 悲しけれ", "lower": "わが身一つの 秋にはあらねど", "upper_reading": "つきみれば ちぢにものこそ かなしけれ", "lower_reading": "わがみひとつの あきにはあらねど"},
    {"n": 24, "poet": "菅家", "upper": "このたびは 幣もとりあへず 手向山", "lower": "もみぢの錦 神のまにまに", "upper_reading": "このたびは ぬさもとりあへず たむけやま", "lower_reading": "もみぢのにしき かみのまにまに"},
    {"n": 25, "poet": "三条右大臣", "upper": "名にしおはば 逢坂山の さねかづら", "lower": "人にしられで くるよしもがな", "upper_reading": "なにしおはば あふさかやまの さねかづら", "lower_reading": "ひとにしられで くるよしもがな"},
    {"n": 26, "poet": "貞信公", "upper": "小倉山 峰のもみぢ葉 心あらば", "lower": "今ひとたびの みゆき待たなむ", "upper_reading": "をぐらやま みねのもみぢば こころあらば", "lower_reading": "いまひとたびの みゆきまたなむ"},
    {"n": 27, "poet": "中納言兼輔", "upper": "みかの原 わきて流るる いづみ川", "lower": "いつ見きとてか 恋しかるらむ", "upper_reading": "みかのはら わきてながるる いづみがは", "lower_reading": "いつみきとてか こひしかるらむ"},
    {"n": 28, "poet": "源宗于朝臣", "upper": "山里は 冬ぞさびしさ まさりける", "lower": "人目も草も かれぬと思へば", "upper_reading": "やまざとは ふゆぞさびしさ まさりける", "lower_reading": "ひとめもくさも かれぬとおもへば"},
    {"n": 29, "poet": "凡河内躬恒", "upper": "心当てに 折らばや折らむ 初霜の", "lower": "おきまどはせる 白菊の花", "upper_reading": "こころあてに をらばやをらむ はつしもの", "lower_reading": "おきまどはせる しらぎくのはな"},
    {"n": 30, "poet": "壬生忠岑", "upper": "有明の つれなく見えし 別れより", "lower": "あかつきばかり 憂きものはなし", "upper_reading": "ありあけの つれなくみえし わかれより", "lower_reading": "あかつきばかり うきものはなし"},
    {"n": 31, "poet": "坂上是則", "upper": "朝ぼらけ 有明の月と 見るまでに", "lower": "吉野の里に 降れる白雪", "upper_reading": "あさぼらけ ありあけのつきと みるまでに", "lower_reading": "よしののさとに ふれるしらゆき"},
    {"n": 32, "poet": "春道列樹", "upper": "山川に 風のかけたる しがらみは", "lower": "流れもあへぬ 紅葉なりけり", "upper_reading": "やまがはに かぜのかけたる しがらみは", "lower_reading": "ながれもあへぬ もみぢなりけり"},
    {"n": 33, "poet": "紀友則", "upper": "久方の 光のどけき 春の日に", "lower": "しづ心なく 花の散るらむ", "upper_reading": "ひさかたの ひかりのどけき はるのひに", "lower_reading": "しづこころなく はなのちるらむ"},
    {"n": 34, "poet": "藤原興風", "upper": "誰をかも 知る人にせむ 高砂の", "lower": "松も昔の 友ならなくに", "upper_reading": "たれをかも しるひとにせむ たかさごの", "lower_reading": "まつもむかしの ともならなくに"},
    {"n": 35, "poet": "紀貫之", "upper": "人はいさ 心も知らず ふるさとは", "lower": "花ぞ昔の 香ににほひける", "upper_reading": "ひとはいさ こころもしらず ふるさとは", "lower_reading": "はなぞむかしの かににほひける"},
    {"n": 36, "poet": "清原深養父", "upper": "夏の夜は まだ宵ながら 明けぬるを", "lower": "雲のいづこに 月やどるらむ", "upper_reading": "なつのよは まだよひながら あけぬるを", "lower_reading": "くものいづこに つきやどるらむ"},
    {"n": 37, "poet": "文屋朝康", "upper": "白露に 風の吹きしく 秋の野は", "lower": "つらぬきとめぬ 玉ぞ散りける", "upper_reading": "しらつゆに かぜのふきしく あきののは", "lower_reading": "つらぬきとめぬ たまぞちりける"},
    {"n": 38, "poet": "右近", "upper": "忘らるる 身をば思はず 誓ひてし", "lower": "人の命の 惜しくもあるかな", "upper_reading": "わすらるる みをばおもはず ちかひてし", "lower_reading": "ひとのいのちの おしくもあるかな"},
    {"n": 39, "poet": "参議等", "upper": "浅茅生の 小野の篠原 しのぶれど", "lower": "あまりてなどか 人の恋しき", "upper_reading": "あさぢふの をののしのはら しのぶれど", "lower_reading": "あまりてなどか ひとのこひしき"},
    {"n": 40, "poet": "平兼盛", "upper": "忍ぶれど 色に出でにけり 我が恋は", "lower": "物や思ふと 人の問ふまで", "upper_reading": "しのぶれど いろにいでにけり わがこひは", "lower_reading": "ものやおもふと ひとのとふまで"},
    {"n": 41, "poet": "壬生忠見", "upper": "恋すてふ 我が名はまだき 立ちにけり", "lower": "人しれずこそ 思ひそめしか", "upper_reading": "こひすてふ わがなはまだき たちにけり", "lower_reading": "ひとしれずこそ おもひそめしか"},
    {"n": 42, "poet": "清原元輔", "upper": "契りきな かたみに袖を しぼりつつ", "lower": "末の松山 波こさじとは", "upper_reading": "ちぎりきな かたみにそでを しぼりつつ", "lower_reading": "すゑのまつやま なみこさじとは"},
    {"n": 43, "poet": "中納言敦忠", "upper": "逢ひ見ての のちの心に くらぶれば", "lower": "昔は物を 思はざりけり", "upper_reading": "あひみての のちのこころに くらぶれば", "lower_reading": "むかしはものを おもはざりけり"},
    {"n": 44, "poet": "中納言朝忠", "upper": "逢ふことの 絶えてしなくは なかなかに", "lower": "人をも身をも 恨みざらまし", "upper_reading": "あふことの たえてしなくは なかなかに", "lower_reading": "ひとをもみをも うらみざらまし"},
    {"n": 45, "poet": "謙徳公", "upper": "あはれとも いふべき人は 思ほえで", "lower": "身のいたづらに なりぬべきかな", "upper_reading": "あはれとも いふべきひとは おもほえで", "lower_reading": "みのいたづらに なりぬべきかな"},
    {"n": 46, "poet": "曾禰好忠", "upper": "由良のとを 渡る舟人 かぢを絶え", "lower": "ゆくへも知らぬ 恋の道かな", "upper_reading": "ゆらのとを わたるふなびと かぢをたえ", "lower_reading": "ゆくへもしらぬ こひのみちかな"},
    {"n": 47, "poet": "恵慶法師", "upper": "八重葎 しげれる宿の さびしきに", "lower": "人こそ見えね 秋は来にけり", "upper_reading": "やへむぐら しげれるやどの さびしきに", "lower_reading": "ひとこそみえね あきはきにけり"},
    {"n": 48, "poet": "源重之", "upper": "風をいたみ 岩うつ波の おのれのみ", "lower": "くだけて物を 思ふころかな", "upper_reading": "かぜをいたみ いはうつなみの おのれのみ", "lower_reading": "くだけてものを おもふころかな"},
    {"n": 49, "poet": "大中臣能宣朝臣", "upper": "御垣守 衛士のたく火の 夜はもえ", "lower": "昼は消えつつ 物をこそ思へ", "upper_reading": "みかきもり ゑじのたくひの よるはもえ", "lower_reading": "ひるはきえつつ ものをこそおもへ"},
    {"n": 50, "poet": "藤原義孝", "upper": "君がため 惜しからざりし いのちさへ", "lower": "長くもがなと 思ひけるかな", "upper_reading": "きみがため おしからざりし いのちさへ", "lower_reading": "ながくもがなと おもひけるかな"},
    {"n": 51, "poet": "藤原実方朝臣", "upper": "かくとだに えやはいぶきの さしも草", "lower": "さしも知らじな もゆる思ひを", "upper_reading": "かくとだに えやはいぶきの さしもぐさ", "lower_reading": "さしもしらじな もゆるおもひを"},
    {"n": 52, "poet": "藤原道信朝臣", "upper": "明けぬれば 暮るるものとは 知りながら", "lower": "なほうらめしき 朝ぼらけかな", "upper_reading": "あけぬれば くるるものとは しりながら", "lower_reading": "なほうらめしき あさぼらけかな"},
    {"n": 53, "poet": "右大将道綱母", "upper": "嘆きつつ ひとり寝る夜の 明くる間は", "lower": "いかに久しき ものとかは知る", "upper_reading": "なげきつつ ひとりねるよの あくるまは", "lower_reading": "いかにひさしき ものとかはしる"},
    {"n": 54, "poet": "儀同三司母", "upper": "忘れじの ゆく末までは かたければ", "lower": "今日を限りの 命ともがな", "upper_reading": "わすれじの ゆくすゑまでは かたければ", "lower_reading": "けふをかぎりの いのちともがな"},
    {"n": 55, "poet": "大納言公任", "upper": "滝の音は たえて久しく なりぬれど", "lower": "名こそ流れて なほ聞こえけれ", "upper_reading": "たきのおとは たえてひさしく なりぬれど", "lower_reading": "なこそながれて なほきこえけれ"},
    {"n": 56, "poet": "和泉式部", "upper": "あらざらむ この世のほかの 思ひ出に", "lower": "いまひとたびの 逢ふこともがな", "upper_reading": "あらざらむ このよのほかの おもひでに", "lower_reading": "いまひとたびの あふこともがな"},
    {"n": 57, "poet": "紫式部", "upper": "めぐり逢ひて 見しやそれとも わかぬ間に", "lower": "雲がくれにし 夜半の月かな", "upper_reading": "めぐりあひて みしやそれとも わかぬまに", "lower_reading": "くもがくれにし よはのつきかな"},
    {"n": 58, "poet": "大弐三位", "upper": "ありま山 猪名の笹原 風吹けば", "lower": "いでそよ人を 忘れやはする", "upper_reading": "ありまやま ゐなのささはら かぜふけば", "lower_reading": "いでそよひとを わすれやはする"},
    {"n": 59, "poet": "赤染衛門", "upper": "やすらはで 寝なましものを 小夜更けて", "lower": "かたぶくまでの 月を見しかな", "upper_reading": "やすらはで ねなましものを さよふけて", "lower_reading": "かたぶくまでの つきをみしかな"},
    {"n": 60, "poet": "小式部内侍", "upper": "大江山 いく野の道の 遠ければ", "lower": "まだふみもみず 天の橋立", "upper_reading": "おほえやま いくののみちの とほければ", "lower_reading": "まだふみもみず あまのはしだて"},
    {"n": 61, "poet": "伊勢大輔", "upper": "いにしへの 奈良の都の 八重桜", "lower": "けふ九重に 匂ひぬるかな", "upper_reading": "いにしへの ならのみやこの やへざくら", "lower_reading": "けふここのへに にほひぬるかな"},
    {"n": 62, "poet": "清少納言", "upper": "夜をこめて 鳥のそらねは はかるとも", "lower": "よに逢坂の 関は許さじ", "upper_reading": "よをこめて とりのそらねは はかるとも", "lower_reading": "よにあふさかの せきはゆるさじ"},
    {"n": 63, "poet": "左京大夫道雅", "upper": "いまはただ 思ひ絶えなむ とばかりを", "lower": "人づてならで 言ふよしもがな", "upper_reading": "いまはただ おもひたえなむ とばかりを", "lower_reading": "ひとづてならで いふよしもがな"},
    {"n": 64, "poet": "中納言定頼", "upper": "朝ぼらけ 宇治の川霧 絶え絶えに", "lower": "あらはれわたる 瀬々の網代木", "upper_reading": "あさぼらけ うぢのかはぎり たえだえに", "lower_reading": "あらはれわたる せぜのあじろぎ"},
    {"n": 65, "poet": "相模", "upper": "恨みわび ほさぬ袖だに あるものを", "lower": "恋にくちなむ 名こそをしけれ", "upper_reading": "うらみわび ほさぬそでだに あるものを", "lower_reading": "こひにくちなむ なこそをしけれ"},
    {"n": 66, "poet": "前大僧正行尊", "upper": "もろともに あはれと思へ 山桜", "lower": "花よりほかに 知る人もなし", "upper_reading": "もろともに あはれとおもへ やまざくら", "lower_reading": "はなよりほかに しるひともなし"},
    {"n": 67, "poet": "周防内侍", "upper": "春の夜の 夢ばかりなる 手枕に", "lower": "かひなく立たむ 名こそをしけれ", "upper_reading": "はるのよの ゆめばかりなる たまくらに", "lower_reading": "かひなくたたむ なこそをしけれ"},
    {"n": 68, "poet": "三条院", "upper": "心にも あらで憂き世に ながらへば", "lower": "恋しかるべき 夜半の月かな", "upper_reading": "こころにも あらでうきよに ながらへば", "lower_reading": "こひしかるべき よはのつきかな"},
    {"n": 69, "poet": "能因法師", "upper": "嵐吹く 三室の山の もみぢ葉は", "lower": "竜田の川の 錦なりけり", "upper_reading": "あらしふく みむろのやまの もみぢばは", "lower_reading": "たつたのかはの にしきなりけり"},
    {"n": 70, "poet": "良暹法師", "upper": "さびしさに 宿を立ち出でて ながむれば", "lower": "いづくも同じ 秋の夕暮", "upper_reading": "さびしさに やどをたちいでて ながむれば", "lower_reading": "いづくもおなじ あきのゆふぐれ"},
    {"n": 71, "poet": "大納言経信", "upper": "夕されば 門田の稲葉 おとづれて", "lower": "蘆のまろやに 秋風ぞ吹く", "upper_reading": "ゆふされば かどたのいなば おとづれて", "lower_reading": "あしのまろやに あきかぜぞふく"},
    {"n": 72, "poet": "祐子内親王家紀伊", "upper": "音に聞く 高師の浜の あだ波は", "lower": "かけじや袖の ぬれもこそすれ", "upper_reading": "おとにきく たかしのはまの あだなみは", "lower_reading": "かけじやそでの ぬれもこそすれ"},
    {"n": 73, "poet": "権中納言匡房", "upper": "高砂の 尾の上の桜 咲きにけり", "lower": "外山の霞 立たずもあらなむ", "upper_reading": "たかさごの をのへのさくら さきにけり", "lower_reading": "とやまのかすみ たたずもあらなむ"},
    {"n": 74, "poet": "源俊頼朝臣", "upper": "憂かりける 人を初瀬の 山おろしよ", "lower": "はげしかれとは 祈らぬものを", "upper_reading": "うかりける ひとをはつせの やまおろしよ", "lower_reading": "はげしかれとは いのらぬものを"},
    {"n": 75, "poet": "藤原基俊", "upper": "契りおきし させもが露を いのちにて", "lower": "あはれ今年の 秋もいぬめり", "upper_reading": "ちぎりおきし させもがつゆを いのちにて", "lower_reading": "あはれことしの あきもいぬめり"},
    {"n": 76, "poet": "法性寺入道前関白太政大臣", "upper": "わたの原 こぎ出でて見れば 久方の", "lower": "雲居にまがふ 沖つ白波", "upper_reading": "わたのはら こぎいでてみれば ひさかたの", "lower_reading": "くもゐにまがふ おきつしらなみ"},
    {"n": 77, "poet": "崇徳院", "upper": "瀬をはやみ 岩にせかるる 滝川の", "lower": "われても末に 逢はむとぞ思ふ", "upper_reading": "せをはやみ いはにせかるる たきがはの", "lower_reading": "われてもすゑに あはむとぞおもふ"},
    {"n": 78, "poet": "源兼昌", "upper": "淡路島 かよふ千鳥の 鳴く声に", "lower": "幾夜寝覚めぬ 須磨の関守", "upper_reading": "あはぢしま かよふちどりの なくこゑに", "lower_reading": "いくよねざめぬ すまのせきもり"},
    {"n": 79, "poet": "左京大夫顕輔", "upper": "秋風に たなびく雲の たえ間より", "lower": "もれ出づる月の 影のさやけさ", "upper_reading": "あきかぜに たなびくくもの たえまより", "lower_reading": "もれいづるつきの かげのさやけさ"},
    {"n": 80, "poet": "待賢門院堀川", "upper": "長からむ 心も知らず 黒髪の", "lower": "みだれて今朝は 物をこそ思へ", "upper_reading": "ながからむ こころもしらず くろかみの", "lower_reading": "みだれてけさは ものをこそおもへ"},
    {"n": 81, "poet": "後徳大寺左大臣", "upper": "ほととぎす 鳴きつる方を ながむれば", "lower": "ただ有明の 月ぞ残れる", "upper_reading": "ほととぎす なきつるかたを ながむれば", "lower_reading": "ただありあけの つきぞのこれる"},
    {"n": 82, "poet": "道因法師", "upper": "思ひわび さても命は あるものを", "lower": "憂きにたへぬは 涙なりけり", "upper_reading": "おもひわび さてもいのちは あるものを", "lower_reading": "うきにたへぬは なみだなりけり"},
    {"n": 83, "poet": "皇太后宮大夫俊成", "upper": "世の中よ 道こそなけれ 思ひ入る", "lower": "山の奥にも 鹿ぞ鳴くなる", "upper_reading": "よのなかよ みちこそなけれ おもひいる", "lower_reading": "やまのおくにも しかぞなくなる"},
    {"n": 84, "poet": "藤原清輔朝臣", "upper": "長らへば またこのごろや しのばれむ", "lower": "憂しと見し世ぞ 今は恋しき", "upper_reading": "ながらへば またこのごろや しのばれむ", "lower_reading": "うしとみしよぞ いまはこひしき"},
    {"n": 85, "poet": "俊恵法師", "upper": "夜もすがら 物思ふころは 明けやらで", "lower": "閨のひまさへ つれなかりけり", "upper_reading": "よもすがら ものおもふころは あけやらで", "lower_reading": "ねやのひまさへ つれなかりけり"},
    {"n": 86, "poet": "西行法師", "upper": "嘆けとて 月やは物を 思はする", "lower": "かこち顔なる わが涙かな", "upper_reading": "なげけとて つきやはものを おもはする", "lower_reading": "かこちがほなる わがなみだかな"},
    {"n": 87, "poet": "寂蓮法師", "upper": "村雨の 露もまだひぬ まきの葉に", "lower": "霧立ちのぼる 秋の夕暮", "upper_reading": "むらさめの つゆもまだひぬ まきのはに", "lower_reading": "きりたちのぼる あきのゆふぐれ"},
    {"n": 88, "poet": "皇嘉門院別当", "upper": "難波江の 葦のかりねの ひとよゆゑ", "lower": "みをつくしてや 恋ひわたるべき", "upper_reading": "なにはえの あしのかりねの ひとよゆゑ", "lower_reading": "みをつくしてや こひわたるべき"},
    {"n": 89, "poet": "式子内親王", "upper": "玉の緒よ 絶えなば絶えね ながらへば", "lower": "忍ぶることの 弱りもぞする", "upper_reading": "たまのをよ たえなばたえね ながらへば", "lower_reading": "しのぶることの よわりもぞする"},
    {"n": 90, "poet": "殷富門院大輔", "upper": "見せばやな 雄島のあまの 袖だにも", "lower": "ぬれにぞぬれし 色はかはらず", "upper_reading": "みせばやな をじまのあまの そでだにも", "lower_reading": "ぬれにぞぬれし いろはかはらず"},
    {"n": 91, "poet": "後京極摂政前太政大臣", "upper": "きりぎりす 鳴くや霜夜の さむしろに", "lower": "衣かたしき ひとりかも寝む", "upper_reading": "きりぎりす なくやしもよの さむしろに", "lower_reading": "ころもかたしき ひとりかもねむ"},
    {"n": 92, "poet": "二条院讃岐", "upper": "わが袖は 潮干に見えぬ 沖の石の", "lower": "人こそ知らね かわくまもなし", "upper_reading": "わがそでは しほひにみえぬ おきのいしの", "lower_reading": "ひとこそしらね かわくまもなし"},
    {"n": 93, "poet": "鎌倉右大臣", "upper": "世の中は つねにもがもな 渚こぐ", "lower": "あまの小舟の 綱手かなしも", "upper_reading": "よのなかは つねにもがもな なぎさこぐ", "lower_reading": "あまのをぶねの つなでかなしも"},
    {"n": 94, "poet": "参議雅経", "upper": "み吉野の 山の秋風 さ夜ふけて", "lower": "ふるさと寒く 衣うつなり", "upper_reading": "みよしのの やまのあきかぜ さよふけて", "lower_reading": "ふるさとさむく ころもうつなり"},
    {"n": 95, "poet": "前大僧正慈円", "upper": "おほけなく 憂き世の民に おほふかな", "lower": "わがたつ杣に 墨染の袖", "upper_reading": "おほけなく うきよのたみに おほふかな", "lower_reading": "わがたつそまに すみぞめのそで"},
    {"n": 96, "poet": "入道前太政大臣", "upper": "花さそふ 嵐の庭の 雪ならで", "lower": "ふりゆくものは わが身なりけり", "upper_reading": "はなさそふ あらしのにはの ゆきならで", "lower_reading": "ふりゆくものは わがみなりけり"},
    {"n": 97, "poet": "権中納言定家", "upper": "来ぬ人を 松帆の浦の 夕なぎに", "lower": "焼くやもしほの 身もこがれつつ", "upper_reading": "こぬひとを まつほのうらの ゆふなぎに", "lower_reading": "やくやもしほの みもこがれつつ"},
    {"n": 98, "poet": "従二位家隆", "upper": "風そよぐ ならの小川の 夕暮は", "lower": "みそぎぞ夏の しるしなりける", "upper_reading": "かぜそよぐ ならのをがはの ゆふぐれは", "lower_reading": "みそぎぞなつの しるしなりける"},
    {"n": 99, "poet": "後鳥羽院", "upper": "人もをし 人もうらめし あぢきなく", "lower": "世を思ふゆゑに 物思ふ身は", "upper_reading": "ひともをし ひともうらめし あぢきなく", "lower_reading": "よをおもふゆゑに ものおもふみは"},
    {"n": 100, "poet": "順徳院", "upper": "百敷や ふるき軒ばの しのぶにも", "lower": "なほあまりある 昔なりけり", "upper_reading": "ももしきや ふるきのきばの しのぶにも", "lower_reading": "なほあまりある むかしなりけり"},
]

BY_NUMBER = {p["n"]: p for p in POEMS}


def poem_label(n):
    return "第" + str(n) + "番"


def full_text(poem):
    return poem["upper"] + " " + poem["lower"]


def quote_text(poem):
    """引用用のプレーンテキスト（見出し＋本文＋歌人＋出典）。"""
    lines = [
        "小倉百人一首 " + poem_label(poem["n"]),
        poem["upper"],
        poem["lower"],
        "（" + poem["upper_reading"] + " / " + poem["lower_reading"] + "）",
        poem["poet"],
        "出典：小倉百人一首（藤原定家撰）",
    ]
    return "\n".join(lines)


def search_poems(q):
    q = (q or "").strip()
    if not q:
        return []
    return [
        p for p in POEMS
        if q in full_text(p)
        or q in p["poet"]
        or q in p["upper_reading"] + p["lower_reading"]
        or q == str(p["n"])
    ]


CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { font-family: "Hiragino Mincho ProN", "Yu Mincho", serif; margin: 0; padding: 16px; line-height: 1.9; }
main { max-width: 760px; margin: 0 auto; }
h1 { font-size: 1.5rem; text-align: center; }
h2 { font-size: 1.15rem; border-bottom: 1px solid #888; padding-bottom: 4px; }
.card { border: 1px solid #999; border-radius: 10px; padding: 16px 20px; margin: 16px 0; }
.poem { font-size: 1.15rem; }
.reading { opacity: 0.75; font-size: 0.9rem; }
.poet { font-weight: bold; text-align: right; }
.label { font-weight: bold; font-size: 1.1rem; }
button, .btn { font-size: 1rem; padding: 8px 16px; border-radius: 8px; border: 1px solid #777; background: transparent; color: inherit; cursor: pointer; text-decoration: none; display: inline-block; margin: 4px 4px 4px 0; }
input[type=text] { font-size: 1rem; padding: 8px; width: 65%; max-width: 420px; }
nav { text-align: center; margin: 12px 0; }
footer { margin-top: 32px; font-size: 0.85rem; opacity: 0.8; text-align: center; }
textarea { width: 100%; min-height: 130px; }
ul.toc { line-height: 2.0; }
"""

SCRIPT = """
function copyQuote(id) {
  var el = document.getElementById(id);
  el.select();
  el.setSelectionRange(0, 99999);
  if (navigator.clipboard) { navigator.clipboard.writeText(el.value); }
  else { document.execCommand('copy'); }
  alert('引用文をコピーしました');
}
"""

PAGE = """<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }}</title><style>{{ css|safe }}</style></head>
<body><main>
<h1>小倉百人一首 引用・検索ツール</h1>
<nav>
<a class="btn" href="{{ url_for('index') }}">ランダム</a>
<a class="btn" href="{{ url_for('all_text') }}">全100首</a>
</nav>
<form method="get" action="{{ url_for('search') }}" style="text-align:center">
<input type="text" name="q" value="{{ q or '' }}" placeholder="キーワード・歌人・読み・番号で検索">
<button type="submit">検索</button>
</form>
{{ body|safe }}
<footer>出典：小倉百人一首（藤原定家撰）。歌は古典作品でパブリックドメインです。読みは歴史的仮名遣いで表記しています。</footer>
</main><script>{{ script|safe }}</script></body></html>"""


def poem_card(poem, quote_id):
    return (
        '<div class="card"><div class="label">小倉百人一首 '
        + poem_label(poem["n"])
        + '</div><div class="poem">'
        + poem["upper"] + "<br>" + poem["lower"]
        + '</div><div class="reading">'
        + poem["upper_reading"] + " / " + poem["lower_reading"]
        + '</div><div class="poet">'
        + poem["poet"]
        + "</div>"
        + '<textarea id="' + quote_id + '" readonly>'
        + quote_text(poem)
        + "</textarea>"
        + '<button onclick="copyQuote(\'' + quote_id + '\')">引用文をコピー</button> '
        + '<a class="btn" href="' + url_for("poem_page", n=poem["n"]) + '">この歌のページ</a>'
        + "</div>"
    )


def render_page(title, body, q=None):
    return render_template_string(
        PAGE, title=title, css=CSS, script=SCRIPT, body=body, q=q
    )


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    poem = random.choice(POEMS)
    body = "<h2>ランダムで一首</h2>" + poem_card(poem, "q0")
    return render_page("小倉百人一首 引用・検索ツール", body)


@app.route("/poem/<int:n>")
def poem_page(n):
    poem = BY_NUMBER.get(n)
    if poem is None:
        return redirect(url_for("index"))
    body = poem_card(poem, "q0")
    nav = ""
    if n > 1:
        nav += '<a class="btn" href="' + url_for("poem_page", n=n - 1) + '">前の一首</a>'
    if n < 100:
        nav += '<a class="btn" href="' + url_for("poem_page", n=n + 1) + '">次の一首</a>'
    return render_page("小倉百人一首 " + poem_label(n), body + nav)


@app.route("/all")
def all_text():
    parts = ["<h2>全100首</h2>"]
    parts.extend(poem_card(p, "q" + str(p["n"])) for p in POEMS)
    return render_page("小倉百人一首 全100首", "".join(parts))


@app.route("/search")
def search():
    q = (request.args.get("q") or "").strip()
    if not q:
        return redirect(url_for("index"))
    hits = search_poems(q)
    if hits:
        body = "<h2>「" + q + "」の検索結果：" + str(len(hits)) + "件</h2>"
        body += "".join(poem_card(p, "q" + str(p["n"])) for p in hits)
    else:
        body = "<h2>「" + q + "」は見つかりませんでした</h2>"
    return render_page("検索結果", body, q=q)


@app.route("/api/random")
def api_random():
    p = random.choice(POEMS)
    return jsonify(poem_json(p))


@app.route("/api/poem/<int:n>")
def api_poem(n):
    p = BY_NUMBER.get(n)
    if p is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(poem_json(p))


@app.route("/api/search")
def api_search():
    q = request.args.get("q") or ""
    return jsonify({"query": q, "results": [poem_json(p) for p in search_poems(q)]})


def poem_json(p):
    return {
        "number": p["n"],
        "label": poem_label(p["n"]),
        "poet": p["poet"],
        "upper": p["upper"],
        "lower": p["lower"],
        "upper_reading": p["upper_reading"],
        "lower_reading": p["lower_reading"],
        "quote": quote_text(p),
    }


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
