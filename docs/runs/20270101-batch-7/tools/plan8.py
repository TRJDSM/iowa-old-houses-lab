import plan7 as P
def own(ip):
    return {**P.own(ip),
 '164':[(10.5,17),(10.5,11.8),(55.3,11.8),(55.3,2.9),(67.9,2.9),(67.9,11.8),(91.2,11.8),(91.2,98.3),(5.9,98.3),(5.9,64),(6.75,64),(6.75,60.9),(7.8,60.9),(7.8,57.9),(6.75,57.9),(6.75,50),(5.9,50),(5.9,34),(7.0,34),(7.0,30.6),(5.9,30.6),(5.9,17)],
 '165':[(7.5,98.9),(82.25,98.9),(82.25,55.8),(81.2,55.8),(81.2,6.3),(84.5,6.3),(84.5,4.4),(7.5,4.4)]}
YIELD={**P.YIELD,'165':['156'],'164':['154']}
GROW={**P.GROW,'166':[[(11,5.3),(18,5.3),(18,98.3),(11,98.3)]]}
CUTS=P.CUTS
TRIM={**P.TRIM,'166':['165'],'163':['164']}
SHOTS=[('e',['164','165'],2000)]
LATE={'165':['164']}
ZOOM=[]
RUN='docs/runs/20270101-batch-7'; REP='data/controls/revised-edge-repairs-20270101g.json'; PREV='data/controls/revised-edge-repairs-20270101f.json'; DATE='2027-01-01'
MOVED=['48','49','164','165']; REISSUE=[]; FULLFRAME=[]; PIECES='data/controls/revised-display-pieces-20270101.json'
META={
'48':('moderate',"Moved. The old position was twisted and skewed, so it was 12 to 15 ft off at the north and 20 to 22 ft off along 9th. It now sits at Sanborn's own scale and is within about 3 ft by lot lines, except along 9th.",'The printed 9th St frontage is 11 to 16 ft from the modern line while the alley behind it is exact, so 9th was probably widened later. The block-edge average (6.6 ft) is mostly that street.'),
'49':('moderate',"Moved and split along 8th St. The old position was turned, so it was 15 to 23 ft off at the north and about right in the center. Both pieces are at Sanborn's own scale, not stretched. The strip from 9th to 8th has its own half-degree turn.",'The west side of 7th is 16 to 18 ft from the modern line. Modern 7th has changed. Lines step slightly along 8th where the pieces meet.'),
'164':('moderate',"New page, at Sanborn's own scale. E Court, E Walnut and the railroad run straight across from 163 to 165.",'Few modern lines survive here: four clear areas by lot lines, one of them about 20 ft off. The joins with 154, 163 and 165 are the main evidence. It meets 163 within about 9 ft and 165 within about 5 to 14 ft across E 11th.'),
'165':('moderate-high',"Moved, mostly a one-degree turn. The old position leaned 7 to 10 ft west at the north and 6 to 10 ft east at the south, and up to 14 ft in the north-south direction. It now sits at Sanborn's own scale and averages 1.7 ft off in 28 checks.",'The west third has no surviving modern lines. Its north-west blocks rest on the rest of the page.'),
'39':(None,'Removed the margin that lay over 48 and 49. Not moved.',''),
'41':(None,'Edge recut to meet 49 along School. Not moved. Its streets now meet 49 within about 3 ft.','One spot is 22 ft off.'),
'42':(None,'Edge recut to meet 49 and 41. Not moved.','Few clear spots. A better-scoring position was rejected because it matched the wrong side of a street.'),
'47':(None,'Edge recut to meet 48 along 11th. Not moved: a true-scale fit helped its north-east but made its south-west worse.','It averages 6 ft off. It and 38 disagree by about 21 ft where they meet.'),
'65a':(None,"Removed the bottom margin, printed 48 and library stamp that covered houses on 48's north side. Not moved.",''),
'65c':(None,'Pending only because it is drawn as one picture with 65a. Its own edge did not change.',''),
'66':(None,'Removed the margin and scale bar that lay over 48 and 49. Not moved.','A sliver of its printed 49 remains in an alley.'),
'67':(None,'Edge recut to meet 49 along its south side. Not moved.',''),
'163':(None,'Edge recut to meet 164. Not moved.','A sliver of its printed 164 remains on E Court.'),
'166':(None,'Edge recut to meet 165 along E 13th. Not moved.','E Walnut is labelled twice, and two scale bars meet at E Vine.'),
}
