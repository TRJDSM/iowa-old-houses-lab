def own(ip):
    F=lambda b=97.5,t=1.3,l=1.2,r=98.3:[(l,t),(r,t),(r,b),(l,b)]
    return {
 '3':F(),'42':F(),'53':F(),
 '30':[(1.2,13.3),(57,13.3),(57,14.6),(98.3,14.6),(98.3,75.4),(87,78),(10,95.5),(1.2,97.5)],
 '13':[(15,21),(90,21),(90,74.8),(74,74.8),(74,75.5),(66.5,75.5),(66.5,76.3),(15,76.3)],
 '17':[(1.2,11),(34,11),(34,4),(58,1.3),(68,1.3),(97,97.5),(1.2,97.5)],
 '221a':[(1.2,1.3),(98.3,1.3),(98.3,82),(48.3,82),(43.3,52.6),(1.2,52.6)],
}
YIELD={'3':['2','8'],'42':['41','49','29','27'],'53':['54a','54b'],'30':['28','12','27'],'13':['30','12'],'17':['18','24','26a','16']}
TRIM={'9':['3','13'],'29':['30'],'8':['13']}
SHOTS=[('s3',['3'],1000),('s13',['13','30'],1500),('s17',['17'],1100),('s42',['42'],1000),('s53',['53'],900),('s221',['221a'],800)]
ZOOM=[]
RUN='docs/runs/20270101-batch-6'; REP='data/controls/revised-edge-repairs-20270101f.json'; PREV='data/controls/revised-edge-repairs-20270101e.json'; DATE='2027-01-01'
MOVED=['3','13','30','42','53']; REISSUE=['8','17','221a']; FULLFRAME=[]
SC="New page, placed at Sanborn's own scale."
META={
'3':('moderate',SC+' The original was 39 ft off. Vine, Market and SW 6th meet 2, 8 and 9.','Half the spots are within 3 ft, but one is 22 ft off. Nothing is shown south or east of it.'),
'13':('moderate-high',SC+' The original was 22 ft off. 6th, Grand, Locust and Walnut meet 8, 9, 12 and 30. An earlier screen rejected stretched fits for this page; this one is not stretched.','One of 10 spots is 16 ft off. The ground east of 4th St is margin from this page.'),
'30':('moderate-low',SC+' Park, 6th, Chestnut and Grand meet 12, 13, 28 and 29.','Averages 8 ft off, and the original averaged 6.5 ft at the same spots. The joins are much better here, but most of these blocks were rebuilt, so the modern lines are a weak check.'),
'42':('moderate-low',SC+' 6th, School and Crocker meet 29 and 41.','Only three clear spots on the ground shown, averaging 7 ft off. 4th St shifts at School as printed.'),
'53':('moderate',SC+' University meets 54.','Only six clear spots, one 9 ft off. Only its south edge touches another page.'),
'17':('moderate','New page at its original position, which fits better than any other. Woodland, High, 12th and Grand meet 16, 18, 24 and 26.','One of 13 spots is 18 ft off.'),
'221a':('moderate-high','New page part at its original position. It already fits within 2 ft.','It stands apart from the rest of the map, so no neighbor confirms it. The boxed south-west inset is not shown.'),
'8':(None,'Edge moved to meet 13 along Walnut. Its own Walnut label is covered there; W. Walnut is still named on 9.','Only eight clear spots. A small wall diagram for 409-411 Court Av, printed in the east margin, is not shown.'),
'9':(None,'Removed the margins that covered buildings on 3 and 13.','Averages 5 ft off.'),
'29':(None,'Removed the margin and scale bar south of Park that covered houses on 30.',''),
}
