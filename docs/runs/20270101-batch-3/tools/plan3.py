def own(ip):
    b=ip('59a',37.6,'59b')
    return {
 '45':[(12.2,7.5),(89,7.5),(89,93.5),(56,93.5),(56,98.3),(12.2,98.3)],
 '46':[(7.8,7),(98.5,7),(98.5,94.1),(7.8,94.1)],
 '62n':[(1.3,9.6),(97,9.6),(97,37),(1.3,37)],
 '80':[(1.3,1.3),(92.9,1.3),(92.9,9),(97,9),(97,94.7),(1.3,94.7)],
 '59b':[(b-.05,1.3),(69.4,1.3),(69.4,97.5),(b-.05,97.5)],
 '59c':[(67.9,1.3),(96.8,1.3),(96.8,97.5),(67.9,97.5)],
 '61a':[(1.3,7),(6,7),(6,1.3),(64.6,1.3),(64.6,95),(1.3,95)],
 '61b':[(63.9,1.3),(94.2,1.3),(94.2,95.6),(63.9,95.6)],
 '11':[(.9,32),(31.6,32),(31.6,12.2),(62.5,12.2),(62.5,10),(98.6,10),(98.6,92),(.9,92)],
}
YIELD={'45':['60w','60e'],'46':['45'],'59b':['59a','60e'],'59c':['59b'],'61a':['59c','62n'],'61b':['61a','63','62n'],'62n':['59c','63','64s'],'80':['79','81'],'11':['6','7','12','18','28']}
TRIM={'73':['80'],'74':['80'],'35':['45'],'26a':['11']}
SHOTS=[('a61',['61a','61b','62n','59b'],1300),('a45',['45','46'],1200),('a80',['80'],1000),('a26',['26a','11'],1200)]
ZOOM=[('80/73/74','80',50,95,140),('80/81','80',95,50,140),('80/79','80',5,45,140),('62/61 18th','62n',35,10,130),('62/63/64','62n',95,20,140),('62/59c','62n',5,15,140),('61a/61b','61a',64,90,130),('46/45/60','46',8,10,130),('45/35','45',20,95,120),('59b/59a','59b',39,60,110),('26a/11','26a',60,92,150),('26a/28','26a',95,50,150)]
RUN='docs/runs/20270101-batch-3'; REP='data/controls/revised-edge-repairs-20270101c.json'; PREV='data/controls/revised-edge-repairs-20270101b.json'; DATE='2027-01-01'
MOVED=['80','62n','46','26a','59b']
REISSUE=['45','59c','61a','61b','11']
SC="Corrected position, at Sanborn's own scale."
FULLFRAME=['62n','26a','59b','46']
META={
'80':('moderate-high',SC+' Batch 2 had it one street width (52 ft) too far north. Jefferson now runs straight into 81, and the alleys and streets meet 73 and 74.','No clear check along Spring Creek.'),
'62n':('moderate-high',SC+' It was one street width (57 ft) too far east. 18th St now runs straight into 61. Gillett to Carpenter only.','The south part of sheet 62, below Carpenter, stays hidden.'),
'46':('moderate-high',SC+' Batch 2 had it 29 ft too far south. University now meets 60 across the street.','Nothing is shown east or south of it yet.'),
'26a':('moderate','Corrected position, at Sanborn\'s own scale, replacing a stretched one.','A few spots are still 6 to 10 ft off. Two scale bars cross at Pleasant and 9th.'),
'59b':('moderate','Moved about 5 ft to fit the block edges better.','Only seven clear spots. 20th and 21st St are labelled twice.'),
'45':(None,'Now draws its last house on 22nd St once, instead of half hidden under 35.','The sheet is about 30 ft short between University and its bottom edge, so the join with 35 is uneven.'),
'59c':(None,'Edge recut to meet the moved 59b.','20th St is labelled twice.'),
'61a':(None,'Edge recut to meet the moved 62.','19th St is labelled by 59 only.'),
'61b':(None,'Edge recut to meet the moved 62.','One of fifteen spots is 9 ft off, near 16th St at the top. 16th St is labelled twice.'),
'11':(None,'Edge recut to meet the moved 26a.','One of 26 spots is 11 ft off. 11th St is labelled twice.'),
'35':(None,'Removed its faint copy of a house on 22nd St that 45 draws whole.',''),
'73':(None,'Removed the margin north of Washington that lay over 80.',''),
'74':(None,'Removed the margin north of Washington, with its printed 80, that lay over 80.',''),
}
