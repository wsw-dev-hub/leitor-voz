import sys; sys.path.insert(0,"/home/claude/cortes")
from variantes import rodar
rodar("artesão (do ˈ em diante)",
 ["u ˌaɾte{X} trˌabˈaʎæ koŋ kˈWmæ.","ˌeli ɛ ũŋ ˌaɾte{X}.","u ˌaɾte{X} ɛ bˈoŋ.","ˌaɾte{X}, vˈeŋ ˈakˈi."],
 [("zˈɐ̃ʊ̃","ɐ̃ʊ̃ (atual)"),("zˈɐ̃w̃","ɐ̃w̃"),("zˈɐʊ̃","ɐʊ̃"),("zˈWŋ","W+ŋ"),("zˈɐ̃ʊ","ɐ̃ʊ"),("zˈaʊ","aʊ (oral, controle)")],"ˈ")
rodar("dominar (do ˈ em diante)",
 ["ɛ prˌesˈizʊ dˌomin{X} a tˈɛkynikæ.","ˌeli kˈɛɾ dˌomin{X}.","kˈAŋ kˈɛɾ dˌomin{X} ʊ kˈoɾpʊ?","dˌomin{X} ɛ dʒifˈisiʊ."],
 [("ˈaɾ","aɾ"),("ˈar","ar (antes de ponto hoje)"),("ˈa","a (sem r)"),("ˈaχ","aχ (carioca)"),("ˈaɹ","aɹ (r inglês)")],"ˈ")
rodar("técnica (palavra toda)",
 ["ɛ prˌesˈizʊ dˌominˈaɾ a {X}.","a {X} ˌezˈiʒi prˌudˈAŋsjæ.","ˌeli domˈĩnæ a {X}.","u ˌaɾtezˈɐ̃ʊ̃ domˈĩnæ a {X} koŋ kˈWmæ."],
 [("tˈɛkynikæ","tɛkynikæ (atual)"),("tˈɛkinikæ","tɛkinikæ"),("tˈɛkɪnikæ","tɛkɪnikæ"),("tˈɛknikæ","tɛknikæ"),("tˈɛkinikɐ","tɛkinikɐ")],None)
rodar("prudência (do ˈ em diante)",
 ["a prˌu{X} ɛ xˈaɾæ.","a tˈɛkynikæ ˌezˈiʒi prˌu{X}.","ˌeli aʒˈiʊ koŋ prˌu{X}.","koŋ prˌu{X}, u ˌaɾtezˈɐ̃ʊ̃ ˌaprˈAŋʤi."],
 [("dˈAŋsjæ","Aŋ (atual)"),("dˈeŋsjæ","eŋ"),("dˈẽsjæ","ẽ (com til)"),("dˈẽjsjæ","ẽj"),("dˈesjæ","e (oral, controle)")],"ˈ")
rodar("prudência: r do 'pr' (palavra toda)",
 ["a {X} ɛ xˈaɾæ.","a tˈɛkynikæ ˌezˈiʒi {X}.","ˌeli aʒˈiʊ koŋ {X}."],
 [("prˌudˈAŋsjæ","pr (atual)"),("pɾˌudˈAŋsjæ","pɾ (batido)")],None,"ˌ")
