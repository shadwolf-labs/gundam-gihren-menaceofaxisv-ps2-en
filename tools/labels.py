"""The short database labels (voice actors, series, sides, model numbers) -> script/en/labels.tsv"""
import os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools')); import script
CV = '''村松康雄=Yasuo Muramatsu;藤城裕士=Yuji Fujishiro;仲木隆司=Takashi Nakaki;細井重之=Shigeyuki Hosoi;永井一郎=Ichiro Nagai;政宗一成=Issei Masamune;曽我部和恭=Kazuyuki Sogabe;石森達幸=Takkou Ishimori;鈴置洋孝=Hirotaka Suzuoki
飯塚昭三=Shozo Iizuka;古谷徹=Toru Furuya;古川登志夫=Toshio Furukawa;鈴木清信=Kiyonobu Suzuki;檜山修之=Nobuyuki Hiyama;井上瑶=Yo Inoue;白石冬美=Fuyumi Shiraishi;鵜飼るみ子=Rumiko Ukai;玄田哲章=Tessho Genda;戸田恵子=Keiko Toda
岡部政明=Masaaki Okabe;西村知道=Tomomichi Nishimura;郷里大輔=Daisuke Gori;キートン山田=Keaton Yamada;石井康嗣=Koji Ishii;林原めぐみ=Megumi Hayashibara;田中秀幸=Hideyuki Tanaka;渡辺猛=Takeshi Watabe;大塚周夫=Chikao Otsuka
菅原正志=Masashi Sugawara;茶風林=Chafurin;戸谷公次=Koji Totani;幹本雄之=Yuji Mikimoto;堀川りょう=Ryo Horikawa;小山茉美=Mami Koyama;－－－－=----;若本規夫=Norio Wakamoto;関智一=Tomokazu Seki;緑川光=Hikaru Midorikawa
銀河万丈=Banjo Ginga;森功至=Katsuji Mori;加藤治=Osamu Kato;佐藤正治=Masaharu Sato;池田勝=Masaru Ikeda;田中正彦=Masahiko Tanaka;池田秀一=Shuichi Ikeda;潘恵子=Keiko Han;筈見純=Jun Hazumi;緒方賢一=Kenichi Ogata
中嶋聡彦=Toshihiko Nakajima;広瀬正志=Masashi Hirose;中谷ゆみ=Yumi Nakatani;二又一成=Issei Futamata;宝亀克寿=Katsuhisa Hoki;徳丸完=Kan Tokumaru;水鳥鐵夫=Tetsuo Mizutori;大友龍三郎=Ryuzaburo Otomo;摩利按世=Ansei Mari
秋元羊介=Yosuke Akimoto;辻谷耕史=Koji Tsujitani;島香裕=Yu Shimaka;小林清志=Kiyoshi Kobayashi;真柴摩利=Mari Mashiba;大塚明夫=Akio Otsuka;井上和彦=Kazuhiko Inoue;中村秀利=Hidetoshi Nakamura;速水奨=Sho Hayami
井上喜久子=Kikuko Inoue;市川治=Osamu Ichikawa;榊原良子=Yoshiko Sakakibara;島田敏=Bin Shimada;山田義晴=Yoshiharu Yamada;飛田展男=Nobuo Tobita;稲葉実=Minoru Inaba;青森伸=Shin Aomori;大塚芳忠=Hochu Otsuka
林真里花=Marika Hayashi;ゆかな=Yukana;浅川悠=Yu Asakawa;津田匠子=Shoko Tsuda;岡本麻弥=Maya Okamoto;塩屋浩三=Kozo Shioya;小杉十郎太=Jurota Kosugi;勝生真沙子=Masako Katsuki;岩居由希子=Yukiko Iwai;堀内賢雄=Kenyu Horiuchi
山下亜矢香=Ayaka Yamashita;カシワクラツトム=Tsutomu Kashiwakura;大林隆介=Ryusuke Obayashi;山寺宏一=Koichi Yamadera;宮本充=Mitsuru Miyamoto;平田広明=Hiroaki Hirata;伊藤美紀=Miki Ito;千葉一伸=Isshin Chiba;藤本譲=Yuzuru Fujimoto
藤原啓治=Keiji Fujiwara;優希比呂=Hiro Yuki;岸野一彦=Kazuhiko Kishino;大滝進矢=Shinya Otaki;上恭ノ介=Kyonosuke Kami;星野充昭=Mitsuaki Hoshino;田原アルノ=Aruno Tahara;掛川裕彦=Hirohiko Kakegawa;福島潤=Jun Fukushima
森川智之=Toshiyuki Morikawa;中博史=Hiroshi Naka;梅津秀行=Hideyuki Umezu;岸野幸正=Yukimasa Kishino;平野正人=Masato Hirano;田口昂=Takashi Taguchi;中田譲治=Joji Nakata;石川英郎=Hideo Ishikawa;長沢美樹=Miki Nagasawa
天田益男=Masuo Amada;土師孝也=Takaya Hashi;楠大典=Taiten Kusunoki;今村直樹=Naoki Imamura;矢尾一樹=Kazuki Yao;菊池正美=Masami Kikuchi;拡森信吾=Shingo Hiromori;島村香織=Kaori Shimamura;百々麻子=Asako Dodo
西前忠久=Tadahisa Saizen;喜多川拓郎=Takuro Kitagawa;牛山茂=Shigeru Ushiyama;沢木郁也=Ikuya Sawaki;浪川大輔=Daisuke Namikawa;藤井佳代子=Kayoko Fujii;川村万梨阿=Maria Kawamura;田中和実=Kazumi Tanaka;松井菜桜子=Naoko Matsui
原えりこ=Eriko Hara;水谷優子=Yuko Mizutani;立木文彦=Fumihiko Tachiki;目黒光祐=Kosuke Meguro;菅原淳一=Junichi Sugawara;龍田直樹=Naoki Tatsuta;斉藤次郎=Jiro Saito;本多知恵子=Chieko Honda;頓宮恭子=Kyoko Tongu
折笠富美子=Fumiko Orikasa;安達忍=Shinobu Adachi;佐々木望=Nozomu Sasaki;伊倉一恵=Kazue Ikura;川上とも子=Tomoko Kawakami;水島大宙=Takahiro Mizushima;清川元夢=Motomu Kiyokawa'''
L = '''機動戦士ガンダム=Mobile Suit Gundam;地球連邦軍=Earth Federation Forces;ゲームオリジナル=Game original;ジオン公国軍=Principality of Zeon;機動戦士ガンダム　第０８ＭＳ小隊=Mobile Suit Gundam: The 08th MS Team
機動戦士Ｚガンダム=Mobile Suit Zeta Gundam;エゥーゴ軍=A.E.U.G.;機動戦士ガンダム００８３　スターダストメモリー=Mobile Suit Gundam 0083: Stardust Memory;ティターンズ軍=Titans
機動戦士ガンダム００８０　ポケットの中の戦争=Mobile Suit Gundam 0080: War in the Pocket;正統ジオン軍=Legitimate Zeon;新生ジオン軍=Zeon Reborn;機動戦士ガンダムＺＺ=Mobile Suit Gundam ZZ;デラーズ・フリート=Delaz Fleet
ＭＳＶ－モビルスーツ・バリエーション=MSV: Mobile Suit Variations;小説「機動戦士ガンダム」=Mobile Suit Gundam (novels);ネオ・ジオン軍=Neo Zeon;アクシズ軍=Axis;機動戦士ガンダム　ＭＳ　ＩＧＬＯＯ=Mobile Suit Gundam MS IGLOO
機動戦士ガンダム　逆襲のシャア=Mobile Suit Gundam: Char's Counterattack;機動戦士ガンダム　閃光のハサウェイ=Mobile Suit Gundam: Hathaway's Flash;マフティー軍=Mafty;ＭＳ－Ｘ－モビルスーツ・ペズン=MS-X: Mobile Suit Pezun
機動戦士ガンダム（小説版）=Mobile Suit Gundam (novels);劇場版　機動戦士ガンダム=Mobile Suit Gundam (films);劇場版　機動戦士Ｚガンダム=Mobile Suit Zeta Gundam (films);ガンダム・センチネル=Gundam Sentinel'''
P = lambda s: dict(x.split('=') for l in s.split('\n') for x in l.split(';'))
def main():
    cv, lab = P(CV), P(L); o = []; bad = []; seen = set()
    for r in script.japanese():
        t = r[5]
        if r[4] != 'text' or t in seen or '|' in t: continue
        seen.add(t); n = unicodedata.normalize('NFKC', t)
        if t.startswith('ＣＶ：') and t[3:] in cv: e = 'CV: ' + cv[t[3:]]
        elif t in lab: e = lab[t]
        elif re.fullmatch(r'[A-Za-zν0-9()/\[\]. \-]+', n): e = n.replace('II', 'II').replace('ν', 'Nu')
        else: bad.append((r[0], t)); continue
        o.append((script.key(t), e, t))
    open(os.path.join(R, 'script', 'en', 'labels.tsv'), 'w', encoding='utf-8', newline='\n').writelines('\t'.join(x) + '\n' for x in o); print(len(o), 'labels; left', [('%04x' % a, b) for a, b in bad][:80])
if __name__ == '__main__': main()
