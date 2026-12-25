"""Sample catalogue. Edit prices and links here. Add photos as static/images/<id>.jpg."""
from urllib.parse import quote_plus
# shoulder, waist, hip half-widths for the illustrations
BODIES = {"Hourglass":(30,16,30),"Pear":(22,19,32),"Apple":(27,31,26),"Rectangle":(25,23,25),"Inverted Triangle":(33,21,22),"Not Sure":(26,22,26)}
COLOURS = {"Hourglass":["#8E1F4F","#0F6B64","#1F2A5C"],"Pear":["#E4572E","#F2E8DC","#2E5EAA"],"Apple":["#33204F","#14594A","#7A1F2B"],"Rectangle":["#D1495B","#EDAE49","#00798C"],"Inverted Triangle":["#26413C","#6B4E71","#3D405B"],"Not Sure":["#1F2A5C","#0F6B64","#8E1F4F"]}
OCCASIONS = ["Casual","Office","Party","Festive"]
H,P,A,R,I = "Hourglass","Pear","Apple","Rectangle","Inverted Triangle"
# gender|category|name|price INR|occasion|colour|flattering bodies|description|why
RAW = [
("Female","Tops","Wrap top",899,"Casual Office","#8E1F4F",[H,A,R],"Soft crossover top.","The V-line lengthens the torso and marks the waist."),
("Female","Kurtis","A-line kurti",1199,"Casual Office Festive","#0F6B64",[P,A,H],"Flared cotton kurti.","It skims the hips without clinging."),
("Female","Dresses","Fit and flare dress",1799,"Casual Party","#E4572E",[H,P,R,I],"Fitted bodice, full skirt.","It defines the waist and adds flow below."),
("Female","Jeans","Bootcut jeans",1599,"Casual","#2E5EAA",[P,I,H],"Mid-rise with a slight flare.","The flare balances shoulders and hips."),
("Female","Sarees","Georgette saree",2499,"Festive Party","#7A1F2B",[H,P,A,R,I],"Light, fluid drape.","Soft fabric follows your shape without bulk."),
("Female","Traditional outfits","Anarkali set",3299,"Festive","#33204F",[A,P,R],"Long flared kurta set.","The high seam and flare give a smooth line."),
("Female","Party wear","Sequin sheath dress",2999,"Party","#1F2A5C",[H,R,I],"Sleek evening dress.","A straight cut shows off balanced or slim hips."),
("Female","Office wear","Tailored blazer set",3499,"Office","#3D405B",[R,P,H],"Blazer and trousers.","Structured shoulders add shape and balance."),
("Male","Shirts","Oxford shirt",1299,"Casual Office","#2E5EAA",[R,I,H,P],"Crisp cotton shirt.","A structured collar frames the shoulders."),
("Male","T-shirts","Crew neck tee",599,"Casual","#D1495B",[I,R,H],"Everyday cotton tee.","A clean fit follows an athletic frame."),
("Male","Trousers","Straight-fit trousers",1499,"Office Casual","#3D405B",[I,A,R,P],"Flat-front trousers.","A straight leg balances the upper body."),
("Male","Jeans","Dark slim-straight jeans",1699,"Casual","#1F2A5C",[H,R,I,A],"Deep indigo denim.","A dark, even wash looks neat and lengthening."),
("Male","Kurtas","Straight cotton kurta",1399,"Casual Festive","#14594A",[A,R,P,H],"Knee-length kurta.","It falls cleanly past the midsection."),
("Male","Traditional outfits","Nehru jacket kurta set",3499,"Festive","#6B4E71",[P,R,A],"Kurta with jacket.","The jacket adds structure up top."),
("Male","Party wear","Velvet blazer",3999,"Party","#7A1F2B",[P,R,H,A],"Rich evening blazer.","Shaped shoulders sharpen the silhouette."),
("Male","Office wear","Two-button suit",5999,"Office","#26413C",[H,R,P,A,I],"Classic work suit.","Tailoring can be adjusted to any frame."),
]
ITEMS = [dict(id=n.lower().replace(" ","-"),gender=g,cat=c,name=n,price=p,occasions=o.split(),colour=col,bodies=b,desc=d,why=w, link="") for g,c,n,p,o,col,b,d,w in RAW]
for i in ITEMS:  # search pages stay valid when single products sell out
    i["link"] = "https://www.amazon.in/s?k="+quote_plus(("women " if i["gender"]=="Female" else "men ")+i["name"])
