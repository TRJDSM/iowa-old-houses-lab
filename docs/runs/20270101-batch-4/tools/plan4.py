def own(ip):
    return {
 '86':[(1.2,1.3),(98,1.3),(98,94.6),(1.2,94.6)],
 '227':[(1.2,1.5),(98.3,1.5),(98.3,97.3),(1.2,97.3)],
 '199':[(1.2,8),(28.2,8),(28.2,12.3),(50.5,12.3),(50.5,11.6),(97.5,11.6),(97.5,97.5),(17.6,97.5),(17.6,62.7),(1.2,62.7)],
 '196':[(1.2,1.3),(98.3,1.3),(98.3,90.4),(21,90.4),(21,94.5),(5,94.5),(5,87.2),(1.2,87.2)],
 '190':[(1.2,1.5),(98.3,1.5),(98.3,97.3),(1.2,97.3)],
 '41':[(1.2,11.6),(35.5,11.6),(35.5,12.2),(65,12.2),(65,11.3),(98,11.3),(98,97.5),(1.2,97.5)],
 '83':[(4.6,1.3),(98.3,1.3),(98.3,97.5),(4.6,97.5)],
 '40':[(1.2,4),(65,4),(65,62),(98.3,62),(98.3,98),(1.2,98)],
 '59c':[(66.4,1.3),(96.8,1.3),(96.8,97.5),(66.4,97.5)],
 '160a':[(1.25,1.3),(88.6,1.3),(85.6,8),(60,98.9),(1.25,98.9)],
 '160b':[(80,1.3),(98.3,1.3),(98.3,98.9),(50,98.9)],
 '170a':[(1.2,1.3),(98.3,1.3),(98.3,57.05),(24,57.05),(24,48),(1.2,48)],
 '170b':[(55.3,57),(98.3,57),(98.3,97.5),(55.3,97.5)],
}
YIELD={'227':['224','225','228','229p1'],'199':['192','200','202'],'196':['199','191','192'],'190':['196','191','182','181'],'41':['27','48','39'],'83':['77','84a','76'],'40':['39','24','28','41'],'59c':['59b','86'],'160a':['159','188','213a','187'],'160b':['160a','188','213a','187'],'170a':['169','171','173'],'170b':['173','170a']}
TRIM={'59a':['86'],'59b':['86'],'49':['41'],'201':['199'],'82':['83'],'27':['40'],'61a':['86']}
SHOTS=[('s160',['160a','160b'],1100)]
ZOOM=[]
RUN='docs/runs/20270101-batch-4'; REP='data/controls/revised-edge-repairs-20270101d.json'; PREV='data/controls/revised-edge-repairs-20270101c.json'; DATE='2027-01-01'
MOVED=['86','227','199','196','190','41','40','160a','160b','170a','170b']; REISSUE=['59a','59b','59c','61a','83']; FULLFRAME=[]
SC="New page, placed at Sanborn's own scale."
META={
'86':('moderate-high',SC+' Clark, 19th and 20th meet 59 and 61.','One of 26 spots is 16 ft off. Nothing is shown north or west of it yet.'),
'227':('moderate-high',SC+' S 7th, Clay and Webster meet 224, 228 and 229.','One of 37 spots is 20 ft off. A building on the west page edge at S Jefferson is cut by the page itself.'),
'199':('moderate-high',SC+' Hubbell, E 9th and Filmore meet 201 and 192.','Half the spots are within 2 ft, but one is 18 ft off.'),
'196':('moderate-high',SC+' Filmore, Fremont and Buchanan meet 191, 192 and 199.','One of 20 spots is 11 ft off. Blank page margins show on the west edge.'),
'190':('moderate-high',SC+' The original was 24 ft off. Pennsylvania, Buchanan and Maple meet 191, 196, 181 and 182.','No neighbor is shown on the west side.'),
'41':('moderate',SC+' 9th, School and Crocker meet 39 and 27.','One spot is 22 ft off. 49 above it is itself about 9 ft off, so lots near the join are a few feet uneven. No clear check east of 6th Ave.'),
'83':('moderate-high','New page at its original position, which fits better than any other.','One of 21 spots is 20 ft off. Nothing is shown north of it.'),
'40':('moderate-high',SC+' Crocker, 9th and Center meet 39 and 27.','One of 12 spots is 15 ft off. Blank paper beside Center is not shown.'),
'160b':('moderate',SC+' Same position as 160a, so E 18th has its printed width.','Averages 6 ft off. Sliding it 50 ft would match the spots better, but would close up E 18th.'),
'170a':('moderate-high',SC+' E Raccoon and SE 4th meet 169, 171 and 173.','One of 17 spots is 14 ft off. 169 and 171 repeat some outlines along E Raccoon.'),
'170b':('moderate',SC+' Same position as 170a; the drawing continues across.','Only five clear spots. The boxed SE 5th and Shaw inset on this page is not shown.'),
'160a':('high','Corrected position. It was one lot width (52 ft) too far east.','None known.'),
'59a':(None,'Removed its outline copies of houses north of Clark, which 86 draws in full.','One spot is 12 ft off.'),
'59b':(None,'Removed its margin north of Clark, now covered by 86.','Only six clear spots. 20th and 21st St are labelled twice.'),
'59c':(None,'Filled the thin white strip along 20th St and met 86 at Clark.','20th St is labelled twice.'),
'61a':(None,'Removed its margin corner now covered by 86.','19th St is labelled by 59 only.'),
'49':(None,'Removed its scale bar and outline copies of houses that 41 draws in full.','Its placement averages about 9 ft off.'),
'82':(None,'Removed the margin east of 4th St that covered house fronts on 83.',''),
'27':(None,'Removed the blank margin west of 9th St that covered houses on 40.',''),
'201':(None,'Removed its scale bar and blank margin south of Hubbell that covered houses on 199.',''),
}
