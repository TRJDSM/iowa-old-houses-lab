def own(ip):
    F=lambda b=97.5,t=1.3,l=1.2,r=98.3:[(l,t),(r,t),(r,b),(l,b)]
    return {
 '2':F(),'5':F(t=1.5),'36':F(),'38':F(98.3),'78':F(t=1.75),'180':F(r=93),
 '89':[(4.2,1.3),(98.3,1.3),(98.3,97.5),(5.3,97.5),(5.3,57),(4.2,57)],'88':F(),
 '70a':[(1.2,6),(34,6),(34,96),(1.2,96)],
 '70b':[(33.9,6),(98.3,6),(98.3,96),(33.9,96)],
 '67':[(1.2,1.3),(35,1.3),(35,14.7),(98.3,14.7),(98.3,96),(64.3,96),(64.3,92.2),(1.2,92.2)],
 '85':[(1.2,1.5),(98.3,1.5),(98.3,93.8),(29.5,93.8),(25,80),(1.2,80)],
}
YIELD={'2':['7','8'],'5':['6','18'],'36':['35','45','46','19','37'],'38':['39','47','37','21'],'78':['77','83'],'180':['153','152'],'88':['89'],'70a':['69','66'],'70b':['70a','66','71b'],'67':['70b','66','68']}
TRIM={'86':['85'],'74':['70a'],'75':['70a','70b'],'76':['70b'],'71b':['67'],'49':['67'],'190':['180'],'181':['180'],'84a':['78']}
SHOTS=[('s67',['67','70a','70b'],1600),('s36',['36'],1000),('s38',['38'],1000),('s2',['2','5'],1500),('s85',['85'],900),('s88',['88','89'],1100),('s78',['78'],900),('s180',['180'],900)]
ZOOM=[]
RUN='docs/runs/20270101-batch-5'; REP='data/controls/revised-edge-repairs-20270101e.json'; PREV='data/controls/revised-edge-repairs-20270101d.json'; DATE='2027-01-01'

MOVED=['2','5','36','38','67','70a','85','88','89','180']; REISSUE=['49','190','181','86','71b']; FULLFRAME=[]
SC="New page, placed at Sanborn's own scale."
META={
'2':('moderate-high',SC+' The original was 22 ft off. SW 7th and SW 8th meet 7 across the tracks.','Half the spots are within 2 ft, but one is 20 ft off. Nothing is shown south, east or west of it.'),
'5':('moderate',SC+' Mulberry and Cherry meet 18 and 6.','Averages 6 ft off. The rail yard has few modern lines to check against.'),
'36':('moderate-high',SC+' 19th, 20th, 21st and Atkins meet 35, 45, 46 and 19.','One of 12 spots is 11 ft off. Atkins and End are labelled twice.'),
'38':('moderate-high',SC+' The original was 22 ft off. Day, School and 12th meet 47 and 39.','One of 10 spots is 20 ft off. 12th and 15th St are labelled twice.'),
'67':('moderate-high',SC+' North and Indiana run straight across from 66. Lots meet 49 and 70.','Half the spots are within 2 ft, but one is 20 ft off.'),
'70a':('moderate-high',SC+' 10th and Forest meet 69.','Only seven clear spots.'),
'70b':('moderate-high','New page part at its original position, which agrees with 70a within 4 ft.','Only eight clear spots. 7th St is labelled twice.'),
'78':('moderate-high','New page at its original position, which fits better than any other.','An earlier test rejected moving it, which agrees with keeping the original. The two bluffside streets have little to check against. Nothing is shown south or east of it.'),
'85':('moderate-high',SC+' 20th and May meet 86.','One of 19 spots is 15 ft off. Nothing is shown north or east of it.'),
'88':('moderate',SC+' Grand runs straight into 89.','Only 89 touches it, so it stands apart from the rest of the map.'),
'89':('moderate',SC+' Grand runs straight into 88.','Only six clear spots, one 11 ft off. Only 88 touches it.'),
'180':('moderate',SC+' E 6th, Lyon and Des Moines meet 181, 153 and 152.','Only two clear spots. The joins with its neighbors carry this one.'),
'49':(None,'Removed the top margin and outline copies of houses that 67 draws in full.','Its placement averages about 9 ft off.'),
'71b':(None,'Removed the dark film strip and margin along Indiana, where 67 begins.','One of 10 spots is 17 ft off.'),
'74':(None,'Removed the margin south of Clark that covered houses on 70.',''),
'75':(None,'Removed the margin and scale bar south of Clark that covered houses on 70.',''),
'76':(None,'Removed the margin south of Clark that covered houses on 70.',''),
'84a':(None,'Removed the margin and scale bar at Washington that covered houses on 78.',''),
'86':(None,'Removed the blank corner that covered houses on 85.','One of 24 spots is 16 ft off.'),
'190':(None,'Removed the blank corner that covered houses on 180.','No neighbor is shown north-west of it.'),
'181':(None,'Edge moved into E 6th St so house fronts on 180 show.','Only seven clear spots.'),
}
