"""Agências e bancos pagos proibidos (08/12/2026, regra do Thiago; Lei 9.610/98). Mesma lista do tema
(inc/compliance-fotos.php). Use AGENCIA.search(texto) no crédito, fonte, legenda ou endereço da foto."""
import re

_AG = [r"getty\s*images?", r"gettyimages", r"bongarts", r"allsport", r"latincontent", r"istock(photo)?",
       r"associated\s+press", r"ap\s+(photo|images)", r"reuters", r"agence\s+france[\s-]presse", r"afp", r"epa(-efe)?", r"efe",
       r"xinhua", r"anadolu", r"imago(\s+images)?", r"alamy", r"shutterstock", r"rex\s+features", r"splash\s+news", r"zuma(\s*press)?",
       r"nurphoto", r"sipa(\s+(press|usa))?", r"dppi", r"icon\s+sport(swire)?", r"action\s+plus", r"offside\s+sports", r"pa\s+images",
       r"press\s+association", r"colorsport", r"imagn", r"usa\s+today\s+sports", r"photogama", r"jam\s+media", r"mexsport",
       r"t[ée]lam", r"fotobaires", r"agif", r"gazeta\s+press", r"folhapress", r"ag[êe]ncia\s+o\s+globo", r"estad[ãa]o\s+conte[úu]do",
       r"lancepress", r"fotoarena", r"brazil\s+photo\s+press", r"framephoto", r"c[óo]digo\s?19", r"futura\s+press", r"raw\s+image",
       r"staff\s+images", r"magnum\s+photos", r"vii\s+photo", r"noor\s+images", r"panos\s+pictures", r"contact\s+press"]
AGENCIA = re.compile(r"\b(" + "|".join(_AG) + r")\b|gettyimages\.|gty\.im", re.I)
MSG = ("foto de agência/banco pago sem licença (Getty, AP, Reuters, AFP, EPA, EFE, IMAGO, AGIF, Gazeta Press, Folhapress, "
       "Estadão Conteúdo, Lancepress...) é proibida (regra 25, 08/12/2026). Use assessoria oficial (Divulgação/Clube, Flickr "
       "oficial), Wikimedia Commons/Flickr livre, Unsplash/Pexels/Pixabay (genérica) ou embed do post oficial.")
