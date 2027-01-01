def own(ip):
    b=ip('61a',64.6,'61b')
    return {
 '6':[(1.3,5.5),(37,5.5),(37,8.5),(98.4,8.5),(98.4,96.6),(1.3,96.6)],
 '8':[(16.9,7.2),(83.5,7.2),(83.5,94.9),(16.9,94.9)],
 '7':[(.6,9),(98.8,9),(98.8,94.6),(.6,94.6)],
 '45':[(12.2,7.5),(89,7.5),(89,93.5),(56,93.5),(56,96.3),(12.2,96.3)],
 '46':[(7.8,7),(98.5,7),(98.5,94.1),(7.8,94.1)],
 '62n':[(1.3,9.6),(97,9.6),(97,37),(1.3,37)],
 '61a':[(1.3,7),(6,7),(6,1.3),(64.6,1.3),(64.6,95),(1.3,95)],
 '61b':[(b-.05,1.3),(94.2,1.3),(94.2,95),(b-.05,95)],
 '80':[(1.3,1.3),(92.9,1.3),(92.9,9),(97,9),(97,95.2),(1.3,95.2)],
 '166':[(15.5,2.5),(84.5,2.5),(86,50),(90,52),(90,57),(79.5,56),(75.7,68.3),(69.6,87.3),(66.5,98.3),(15.5,98.3)],
 '181':[(4.6,7.6),(10,7.6),(49.5,17.1),(49.5,32.3),(88,32.3),(87,38.6),(80,61.5),(78.8,69),(75.8,95.5),(4.6,95.5)],
 '184':[(8.8,2),(98.3,2),(98.3,97.3),(8.8,97.3)],
 '154':[(1.2,1.6),(96.8,1.6),(96.8,96.5),(6,96.5),(6,64.5),(1.2,64.5)],
 '12':[(16,11.6),(83,11.6),(83,92),(16,92)],
 '11':[(.9,32.6),(32,32.6),(32,12.2),(62.5,12.2),(62.5,10),(98.6,10),(98.6,92),(.9,92)],
}
YIELD={'154':['163','182','153','181'],'6':['18'],'7':['6','8'],'45':['60w','60e'],'46':['45'],'61a':['59c','62n'],'61b':['63','62n'],'62n':['59c','63'],'80':['79','81','74','73','75'],'166':['165','156','167'],'181':['153','191'],'184':['183','185','193','156'],'12':['7','24','28'],'11':['6','7','12','18','28']}
TRIM={'9':['8'],'182':['181'],'26a':['11']}
SHOTS=[('a6',['6','7','8','11','12'],1700),('a61',['61a','61b','62n'],1100),('a45',['45','46'],1100),('a80',['80'],1000),('a166',['166'],1000),('a181',['181'],1000),('a184',['184'],1000)]
ZOOM=[('6/11 Walnut','6',60,9,150),('6/7 9th St','7',2,50,150),('7/12 Walnut','7',50,10,150),('7/8 6th Av','8',18,45,150),('8/9 4th St','8',84,45,170),('11/12 8th','12',17,45,150),('11/28/26a','11',62,12,150),('11/18/6','6',34,7,140),('45/46','46',3,50,130),('61a/59c','61a',3,55,130),('61/62 Gillett','61a',45,94,140),('61a/61b','61a',64,60,120),('80/81','80',95,55,140),('80/79','80',4,60,140),('166/165/156','166',16,8,150),('166/167','166',86,48,140),('181/182','181',82,55,160),('181/153/154','181',74,94,150),('184/183','184',11,50,140),('184/193','184',50,4,140)]
RUN='docs/runs/20270101-batch-2'; REP='data/controls/revised-edge-repairs-20270101b.json'; PREV='data/controls/revised-edge-repairs-20270101a.json'; DATE='2027-01-01'
MOVED=['6','7','8','11','46','61a','61b','80','166','181','184']
REISSUE=['12','154']
SC="Corrected position, at Sanborn's own scale."
META={
'6':('moderate-high',SC+' The old one squeezed the sheet.','One of 28 spots is 18 ft off. 9th St is labelled twice. Nothing is shown south of Vine yet.'),
'7':('moderate-high',SC,'Spots near 6th Ave are 6 to 10 ft off. 9th St is labelled twice. It covers the ground where 12 printed its Younkers fire-protection note.'),
'8':('moderate-high',SC+' The old one squeezed the sheet.','Only nine clear spots on the ground shown. A small wall diagram for 409-411 Court Av, printed in the east margin, is not shown.'),
'45':('moderate-high','First display at the original position.','No clear check on the west edge at 22nd St.'),
'46':('moderate',SC,'One of twelve spots is 21 ft off, near the south edge. Nothing is shown east or south of it yet.'),
'61a':('moderate-high',SC+' The old one squeezed this strip.','19th St is labelled by 59 only.'),
'61b':('moderate-high',SC,'One of fifteen spots is 9 ft off, near 16th St at the top. 16th St is labelled twice.'),
'62n':('moderate','First display at the original position, Gillett to Carpenter only.','The south part of sheet 62, below Carpenter, stays hidden.'),
'80':('moderate-high',SC+' The old one squeezed the sheet.','Two spots near Franklin and 10th are about 10 ft off. No clear check along Spring Creek.'),
'166':('moderate',SC,'Only seven clear spots. E Walnut is labelled twice, and a scale bar sits in E Vine.'),
'181':('moderate-high',SC+' It now meets Pennsylvania evenly.','Only seven clear spots on the ground shown. North of Maple, only the blocks west of E 7th are shown.'),
'184':('moderate-high',SC,'Page numbers from 184 and 185 overlap at Walker.'),
'11':('moderate-high',SC+' It was approved while stretched and about 10 ft off. Walnut and High now run straight into 6, 12 and 28.','One of 26 spots is 11 ft off. 11th St is labelled twice.'),
'12':(None,'Gives up its bottom margin to 7 and meets the corrected 11 at 8th St.','Its Younkers fire-protection note was printed over ground that 7 draws, so the note now shows only on the Full Map. High St joins at a slight angle to 24.'),
'154':(None,'Its west edge now closes the white wedge beside 153 and 181.','Only eight spots, none on the Capitol grounds.'),
'9':(None,'Removed the blank margin, compass and partial outlines west of 4th St that lay over 8.',''),
'26a':(None,'Removed the margin, scale bar and partial outlines south of High and Grand that lay over 11.',''),
'182':(None,'Removed the margin west of Pennsylvania that lay over houses and a church on 181.',''),
}
