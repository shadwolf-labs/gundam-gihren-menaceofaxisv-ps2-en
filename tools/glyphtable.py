"""Letter shapes (22x22 cells, 4 bits) -> characters. 1,705 shapes come with their codes from the font of the PS2 sister game (same typeface);
the other 237 were read by eye. Table saved in script/glyphs.pkl (made by  glyphtable.py  from work/cells.pkl, work/zfont.pkl, work/unk.pkl)."""
import os, pickle
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EYE = ('k翻盟νγ閃怯募療斉諾騙凌鹵茨塩浩樹遽惹皆催蛮席律麻菊偏t客x鈍抹朽戯苛毒擢挫駕弥岩漁涙緯吾蹴淳貧蒙昧冥嫁儂壁停狩兆“辿瑶嗣磊拾糾粗悠欧州拓牛茂瓦礫佳勤梨阿忌頓'
       '嘆bi硬逐把e蔑楚歌箱猫棒売ゆ寂妄晒閥枯惰肺浄沽券穫訃旦砦狗跳巴熾牙憾控葛拍剥蒼棲鐵賊窶淡遵奉嘱冒靭逼鮫楠股挺敷稀咎菜桜尖祐笠嫉詣毛或絵喪纏矯唆遮液譜暫剤α鍾乳'
       '揃d疇鋳遥躯貨商汲惧尚肥較三須肝♪揆字漲贖舐躊躇跪袋胃褒拳鄭髪館轡鳴杵緩狭吐叡渇貯謳薙岐傀儡已措診微旨勿泡謙遜祥欺瞞梁―准叫漆沼晰飽震撼‥搾贄綱蝙蝠痍垣於')
def table(): return pickle.load(open(os.path.join(R, 'script', 'glyphs.pkl'), 'rb'))
if __name__ == '__main__':
    F = pickle.load(open(os.path.join(R, 'work', 'zfont.pkl'), 'rb')); U = pickle.load(open(os.path.join(R, 'work', 'unk.pkl'), 'rb')); assert len(U) == len(EYE), (len(U), len(EYE))
    F[bytes(484)] = '\u3000'; F.update(zip(U, EYE)); pickle.dump(F, open(os.path.join(R, 'script', 'glyphs.pkl'), 'wb')); print(len(F))
