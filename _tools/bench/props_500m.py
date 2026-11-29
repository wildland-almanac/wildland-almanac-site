"""Content of the global 500 m benchmark pages. props(D) returns the pages with every number formatted from D
(bench_global_data.json, assembled from the release files and their evaluation readouts). Scope (2026-11-29): global constraints, other geospatial products and the 30 m Almanac over
CONUS; no field plots or local data. Public text carries no method detail (credit-level only).
Panel js runs as (function(el){...})(panel element) with D in scope."""

PENDING_30M = 'Arrives with the CONUS 2027.0 30 m release: the 500 m layers are compared with the 30 m layers over the contiguous U.S.'
REG = {'N America': 'North America', 'S America': 'South America', 'Europe': 'Europe', 'Russia': 'Russia', 'Asia': 'Asia (excl. Russia)',
       'Africa': 'Africa', 'Oceania': 'Oceania'}
BANDS = [('boreal >=50N', 'North of 50° N'), ('N temperate', '23.5–50° N'), ('tropics', 'Tropics'), ('S temperate', 'South of 23.5° S')]


def f1(v):
    return f'{v:,.1f}'


def f0(v):
    return f'{v:,.0f}'


def props(D):
    cd, w, g, B = D['cd'], D['water'], D['gpp'], D['bench']
    R = cd['region']
    yrs = D['years']
    aet = D['aet_tkm3'][:yrs.index(2023) + 1]
    ro = D['runoff_tkm3'][:yrs.index(2023) + 1]
    gpp = D['gpp_pgc']
    ctx = w['context']
    et_rows = [('This dataset, 2003–2023', min(aet), max(aet), 'annual totals, range', True),
               ('GLEAM v4.2a, 2010 and 2020', w['totals']['2020']['gleam'], w['totals']['2010']['gleam'], 'all land', False),
               ('Oki & Kanae 2006', 65.5, 65.5, 'precipitation minus runoff', False),
               ('Pan et al. 2020', 65.6, 68.7, 'ensembles', False),
               ('MOD16 (Mu et al. 2011)', 62.8, 62.8, 'vegetated land', False),
               ('FLUXCOM', 75.6, 75.6, 'flux-tower upscaling', False),
               ('X-BASE', 74.7, 74.7, 'flux-tower upscaling', False),
               ('Energy budget', 72.0, 73.0, '', False)]
    for _, lo, hi, _n, ours in et_rows:          # literature rows must match the readout's context line
        if not ours and 'GLEAM v4' not in _:
            assert (f'{lo}' in ctx or f'{lo:.0f}' in ctx) and (f'{hi}' in ctx or f'{hi:.0f}' in ctx), (_, ctx)
    gpp_rows = [('This dataset, 2003–2025', min(gpp), max(gpp), 'annual totals, range', True),
                ('MODIS MOD17, 2010 and 2020', g['2010']['mod17'], g['2020']['mod17'], 'on cells where both exist', False)] + \
               [(n, lo, hi, note, False) for n, lo, hi, note in D['lit']['gpp']]
    gap = (1 - sum(ro) / len(ro) / 37.3) * 100
    rf = D['refs']
    cci20 = (rf['cci_ours_pg'][rf['cci_years'].index(2020)], rf['cci_ref_pg'][rf['cci_years'].index(2020)])
    i15, i24 = rf['cci_years'].index(2015), rf['cci_years'].index(2024)
    cci_d = (rf['cci_ours_pg'][i24] - rf['cci_ours_pg'][i15], rf['cci_ref_pg'][i24] - rf['cci_ref_pg'][i15])
    cr = rf['cci_region_2020']
    gr = rf['grun_region']
    grun_gap = (1 - sum(rf['grun_ours_tkm3']) / sum(rf['grun_ref_tkm3'])) * 100
    t20 = [c for c in D['tiles']['gpp']['2020']]
    sav = sorted(t20, key=lambda c: -c[2])[:6]

    P = []
    # ---------------------------------------------------------------- cover and canopy height
    P.append(dict(
        slug='global-cover', name='Cover and canopy height', layer='Veg_TreeFrac · _ShrubFrac · _HerbFrac · _BareFrac · Veg_CanopyHt',
        one='Tree cover matches its Copernicus reference level region by region, and its change agrees in direction with MODIS '
            'tree cover in six of seven regions. The size of change is less certain, and South America disagrees.',
        hi='Tree-cover level and pattern; the direction of tree-cover change in most regions and cover classes',
        lo='The size of cover change; South America; shrub cover; canopy height without an independent check',
        intro='Cover levels were compared with the Copernicus global land-cover fractions, tree-cover change with the MODIS '
              'vegetation continuous fields product (MOD44B) on the cells where both are valid, and every layer with reference '
              'data withheld from training.',
        maps=[dict(name='tree_2020', capt='Tree cover · Global', when='2020', scale='green', lo='0', hi='100 %', unit='tree cover',
                   alt='Map of tree cover in 2020, highest in the humid tropics and boreal forests')],
        panels=[
            dict(id='b', title='Skill against reference data withheld from training', sub='R², all MODIS tiles',
                 js="WAC.hbar(el,{items:D.skill.map(s=>({label:s[1],value:s[2]})),fmt:(v,t)=>v.toFixed(t?1:2),color:'var(--s1)',unit:'R²'});"),
            dict(id='c', title='Mean tree cover against Copernicus LC100, 2019', sub='% of each region, same cells',
                 js="const R=D.cd.region,K=" + repr(list(REG)) + ",N=" + repr(list(REG.values())) + ";"
                    "WAC.group(el,{groups:N.map(n=>n.replace(' (excl. Russia)','')),fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1)+' %',"
                    "series:[{name:'Copernicus LC100',values:K.map(k=>R[k].lc100),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k].ours19),color:'var(--s1)'}]});"),
            dict(id='d', title='Tree-cover change against MODIS MOD44B, 2003 to 2023', sub='Mha of tree cover, cells where both are valid',
                 js="const R=D.cd.region,K=" + repr(list(REG)) + ",N=" + repr(list(REG.values())) + ";"
                    "WAC.group(el,{groups:N.map(n=>n.replace(' (excl. Russia)','')),fmt:(v,t)=>(v>0?'+':'')+(t?Math.round(v):v.toFixed(1)),ref:[],"
                    "series:[{name:'MODIS MOD44B',values:K.map(k=>R[k].m44bchg),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k].oursPchg),color:'var(--s1)'}]});"),
            dict(id='e', title='The same change by starting tree cover', sub='Mha, by tree cover in 2003–05',
                 js="const C=D.cd.tclass,K=['tree<10','tree10-30','tree30-60','tree>=60'],N=['Under 10 %','10–30 %','30–60 %','60 % and over'];"
                    "WAC.group(el,{groups:N,fmt:(v,t)=>(v>0?'+':'')+(t?Math.round(v):v.toFixed(1)),"
                    "series:[{name:'MODIS MOD44B',values:K.map(k=>C[k].m44bchg),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>C[k].oursPchg),color:'var(--s1)'}]});"),
            dict(id='f', title='Shrub, herbaceous and bare cover against RCMAP', sub='contiguous U.S.', pending='Needs the RCMAP rangeland cover layers for the contiguous U.S. (a download).'),
            dict(id='g', title='Cover and canopy height against the 30 m Almanac', sub='contiguous U.S.', pending=PENDING_30M),
        ],
        ev=dict(
            ext_s=[f"R² against reference data withheld from training: tree {D['skill'][0][2]:.2f}, herbaceous {D['skill'][1][2]:.2f}, "
                   f"bare {D['skill'][3][2]:.2f}, canopy height {D['skill'][2][2]:.2f}, shrub {D['skill'][5][2]:.2f} [b]"],
            ext_w=['The withheld data come from the same reference products used in training, so this measures transfer to new places, not independent accuracy',
                   'No independent global record of canopy height is compared here'],
            int_s=['Two full processing runs agree cell by cell (r ≥ 0.999 for every cover layer and canopy height, 2003–2025)'],
            int_w=['Part of the dryland greening, and most of the change after 2022, comes from drift in the aging MODIS sensors',
                   'The four covers are mapped separately and need not sum to 100 %'],
            crx_s=[f"Mean tree cover within about a point of Copernicus LC100 in most regions; globally {cd['world'][1]} % against {cd['world'][0]} % [c]",
                   'Tree-cover change has the same direction as MODIS MOD44B in six of seven regions and in every starting-cover class: gains in open and partly wooded land, losses in dense forest [d, e]'],
            crx_w=['LC100 is the training reference, so level agreement is expected rather than proof',
                   f"South America loses {abs(R['S America']['oursPchg']):.0f} Mha where MOD44B gains {R['S America']['m44bchg']:.0f} [d]",
                   f"Gains run larger than MOD44B's in North America, Russia and Asia; Oceania's level is low ({R['Oceania']['ours19']} % against {R['Oceania']['lc100']} %) [c, d]"],
        ),
        spec=[('Layers', '<code>Veg_TreeFrac</code>, <code>Veg_ShrubFrac</code>, <code>Veg_HerbFrac</code>, <code>Veg_BareFrac</code>, <code>Veg_CanopyHt</code>'),
              ('Copernicus LC100', 'Global Land Cover 100 m, Collection 3, epoch 2019 (Buchhorn et al. 2020): tree, shrub, grass and bare fractions'),
              ('MODIS MOD44B', 'Vegetation continuous fields, Collection 6.1: percent tree cover, on cells where both products are valid'),
              ('GEDI L3', 'Gridded relative height rh100 (canopy top height)'),
              ('Note', 'Regional values in c–e were computed before the release clipped covers to 0–100 %; the clipping changes regional tree-cover totals by under 0.5 %')],
    ))
    # ---------------------------------------------------------------- biomass
    xr = D['xu']
    P.append(dict(
        slug='global-biomass', name='Aboveground biomass', layer='Carbon_AGB',
        one='Biomass levels match GEDI lidar in most regions, and the global stock fits published estimates once roots are added. '
            'The boreal north, beyond GEDI\'s reach, is extrapolated and reads high.',
        hi='Biomass level and pattern south of 51.6° N; the global stock',
        lo='The boreal north; biomass change over the record; South America\'s level',
        intro='Biomass levels were compared with GEDI spaceborne lidar on the same cells, the global stock and its change with the '
              'live biomass record of Xu et al. (2021), and levels and change with the ESA CCI Biomass maps on common land.',
        maps=[dict(name='agb_2020', capt='Aboveground biomass · Global', when='2020', scale='teal', lo='0', hi='300 Mg/ha', unit='dry mass',
                   alt='Map of aboveground biomass in 2020')],
        panels=[
            dict(id='b', title='Mean biomass against GEDI L4B, 2019–22', sub='Mg/ha, same cells, by region',
                 js="const R=D.cd.region,K=" + repr(list(REG)) + ",N=" + repr(list(REG.values())) + ";"
                    "WAC.group(el,{groups:N.map(n=>n.replace(' (excl. Russia)','')),fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1)+' Mg/ha',"
                    "series:[{name:'GEDI L4B',values:K.map(k=>R[k].gedi),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k].oursAGB),color:'var(--s1)'}]});"),
            dict(id='c', title='The same by latitude band', sub='Mg/ha; GEDI collects data only south of 51.6° N',
                 js="const R=D.cd.band,K=" + repr([b for b, _ in BANDS]) + ",N=" + repr([n for _, n in BANDS]) + ";"
                    "WAC.group(el,{groups:N,fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1)+' Mg/ha',"
                    "series:[{name:'GEDI L4B',values:K.map(k=>R[k].gedi),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k].oursAGB),color:'var(--s1)'}]});"),
            dict(id='d', title='Against Xu et al. (2021) live biomass carbon', sub='Pg C; this dataset above ground only, Xu above and below ground',
                 js="WAC.line(el,{x:D.xu.years,series:[{name:'Xu et al. 2021',values:D.xu.xu,color:'var(--s2)'},{name:'This dataset',values:D.xu.ours,color:'var(--s1)'}],"
                    "fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)+' Pg C'),zero:true,h:220});"),
            dict(id='e', title='Against ESA CCI Biomass v7.0, through time', sub=f"Pg dry mass on common land ({rf['cci_area_mkm2']} million km²); CCI has no 2013–14 maps",
                 js="const F=D.refs,Y=[];for(let y=2005;y<=2024;y++)Y.push(y);const pick=a=>Y.map(y=>{const i=F.cci_years.indexOf(y);return i<0?null:a[i];});"
                    "WAC.line(el,{x:Y,series:[{name:'ESA CCI',values:pick(F.cci_ref_pg),color:'var(--s2)'},{name:'This dataset',values:pick(F.cci_ours_pg),color:'var(--s1)'}],"
                    "fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)+' Pg'),prov:[2024,2024],h:220});"),
            dict(id='f', title='Against ESA CCI Biomass by region, 2020', sub='Pg dry mass on common land',
                 js="const R=D.refs.cci_region_2020,K=" + repr(list(REG)) + ",N=" + repr(list(REG.values())) + ";"
                    "WAC.group(el,{groups:N.map(n=>n.replace(' (excl. Russia)','')),fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1)+' Pg',"
                    "series:[{name:'ESA CCI',values:K.map(k=>R[k][1]),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k][0]),color:'var(--s1)'}]});"),
            dict(id='g', title='Biomass against the 30 m Almanac', sub='contiguous U.S.', pending=PENDING_30M),
        ],
        ev=dict(
            ext_s=[f"The global stock, {D['agb_global_pg'][0]:.0f} Pg of dry matter in 2003 (about {D['agb_global_pg'][0] * 0.47:.0f} Pg C above ground), "
                   f"is consistent with Xu et al. (2021): their live carbon, above and below ground, is {xr['ratio']:.2f} times ours, in line with typical root fractions [d]"],
            ext_w=[f"Biomass rises faster than in Xu's record: +{(xr['ours'][-1] / xr['ours'][0] - 1) * 100:.1f} % against +{(xr['xu'][-1] / xr['xu'][0] - 1) * 100:.1f} % over "
                   f"{xr['years'][0]}–{xr['years'][-1]} [d], mostly in the boreal and temperate north"],
            int_s=['Two full processing runs agree cell by cell (r ≥ 0.999, 2003–2025)'],
            int_w=['Late-record brightening of the MODIS sensors inflates biomass in 2024–25'],
            crx_s=[f"Close to GEDI in North America ({R['N America']['oursAGB']} against {R['N America']['gedi']} Mg/ha), Africa "
                   f"({R['Africa']['oursAGB']} against {R['Africa']['gedi']}) and the northern temperate band; globally {cd['world'][3]} against {cd['world'][2]} Mg/ha [b, c]",
                   f"Matches ESA CCI Biomass cell by cell (r {rf['cci_cell_2020']['r']:.2f} at 0.5°), within {abs(cci20[0] / cci20[1] - 1) * 100:.0f} % in total on common land, "
                   f"and since 2015 both records gain at a similar rate (+{cci_d[0]:.0f} against +{cci_d[1]:.0f} Pg, 2015–2024) [e, f]"],
            crx_w=['GEDI is the training reference, so level agreement is expected rather than proof',
                   f"Against ESA CCI, Russia reads {(cr['Russia'][0] / cr['Russia'][1] - 1) * 100:.0f} % high, and South America and Africa about "
                   f"{abs((cr['S America'][0] / cr['S America'][1] - 1) * 100):.0f} % and {abs((cr['Africa'][0] / cr['Africa'][1] - 1) * 100):.0f} % low; "
                   f"the range is compressed (slope {rf['cci_cell_2020']['slope']:.2f}) [f]",
                   f"South America reads {(R['S America']['oursAGB'] / R['S America']['gedi'] - 1) * 100:.0f} % above GEDI [b]",
                   f"North of 50° N biomass reads {cd['band']['boreal >=50N']['oursAGB']} against GEDI's {cd['band']['boreal >=50N']['gedi']} Mg/ha where GEDI has data, and is extrapolated beyond 51.6° N [c]"],
        ),
        spec=[('Layer', '<code>Carbon_AGB</code>'), ('GEDI L4B', 'Gridded aboveground biomass density, Version 2.1, 2019–2022, same cells'),
              ('Xu et al. 2021', 'Global live woody biomass carbon (above and below ground), 0.1° bins with at least 90 % coverage; compared on an earlier build that matches the release within 0.1 %'),
              ('ESA CCI Biomass', 'v7.0 (Santoro & Cartus 2026), 0.1° maps for 2005–2012 and 2015–2024, compared on 0.5° cells at least 80 % covered by this dataset and summed over the same land; the 2012 to 2015 step in CCI reflects a change of radar satellites')],
    ))
    # ---------------------------------------------------------------- disturbance
    P.append(dict(
        slug='global-disturbance', name='Disturbance', layer='Disturbance_Occurrence · _TreeFrac · _AGB',
        one='Does the global record find real forest loss, in the right place and the right year? Against Landsat-based maps of '
            'forest loss, mostly yes. It under-sizes losses and misses small or low-severity events.',
        hi='Where and when abrupt forest loss happened in moist tropical, temperate and boreal forest; stand-replacing fire; large tropical clearing',
        lo='The size of each loss; dry tropical forest; small clearings; understory, savanna and grassland fire; disturbance outside forests',
        intro='Mapped tree-cover losses of 10 percentage points or more were checked against three independent records: annual forest '
              'loss from Landsat (Hansen Global Forest Change), deforestation in the humid tropics (JRC Tropical Moist Forest) and '
              'burned area (MODIS MCD64A1). The forest test covers 26 MODIS tiles across the moist and dry tropics and the temperate '
              'and boreal zones, in cells with at least 30 % tree cover in 2003–05.',
        maps=[dict(name='loss_cum', capt='Tree cover lost to abrupt disturbance · Global', when='2004–2025', scale='loss', lo='0', hi='20 pp',
                   unit='tree cover lost, averaged over each ~9 km block', alt='Map of tree cover lost to abrupt disturbance, 2004-2025')],
        panels=[
            dict(id='b', title='Mapped losses that match Landsat forest loss', sub='share of mapped events with Hansen loss within a year, against the chance rate',
                 js="const B=D.bench,G=[['ALL','All forest'],['moist tropics','Moist tropics'],['dry tropics','Dry tropics'],['temperate','Temperate'],['boreal','Boreal']];"
                    "WAC.group(el,{groups:G.map(g=>g[1]),yMax:1,fmt:(v,t)=>Math.round(100*v)+(t?'%':' %'),series:[{name:'Match Landsat loss',values:G.map(g=>B.groups[g[0]].prec),color:'var(--s1)'},{name:'Chance rate',values:G.map(g=>B.groups[g[0]].base),color:'var(--s2)'}]});"),
            dict(id='c', title='Landsat forest loss that is detected', sub='share of Hansen loss cells, by the size of the loss (all forest)',
                 js="const B=D.bench;WAC.group(el,{groups:['5–10 pts','10–25 pts','25–50 pts','50–100 pts'],yMax:1,fmt:(v,t)=>Math.round(100*v)+(t?'%':' %'),"
                    "series:[{name:'Any detected disturbance',values:B.recall.any,color:'var(--s1)'},{name:'A mapped loss of 10 points or more',values:B.recall.event,color:'var(--s2)'}]});"),
            dict(id='d', title='Agreement holds through time', sub='share of mapped events matching Hansen, by period',
                 js="const B=D.bench,G=[['ALL','All forest'],['moist tropics','Moist tropics'],['dry tropics','Dry tropics'],['temperate','Temperate'],['boreal','Boreal']];"
                    "WAC.group(el,{groups:G.map(g=>g[1]),yMax:1,fmt:(v,t)=>Math.round(100*v)+(t?'%':' %'),series:[['p1','2004–10','var(--s1)'],['p2','2011–16','var(--s2)'],['p3','2017–22','var(--s3)']].map(p=>({name:p[1],values:G.map(g=>B.groups[g[0]][p[0]]),color:p[2]}))});"),
            dict(id='e', title='Tropical deforestation detected', sub='share of JRC deforested cells with a detected disturbance that year or the next',
                 js="const B=D.bench;WAC.hbar(el,{items:[{label:'All humid tropics',value:B.tmf_all},{label:'South America',value:B.tmf['S America']},{label:'Asia',value:B.tmf['Asia']},{label:'Central America',value:B.tmf['N America']},{label:'Africa',value:B.tmf['Africa']}],fmt:(v,t)=>Math.round(100*v)+(t?'%':' %'),color:'var(--s1)',unit:'share detected'});"),
            dict(id='f', title='Burned forest in California, three records', sub='share of cells 75–100 % burned (state fire perimeters) that each record flags',
                 js="WAC.hbar(el,{items:[{label:'Almanac 30 m',value:0.94},{label:'MODIS burned area',value:0.88},{label:'Almanac 500 m',value:0.81,color:'var(--s2)'}],fmt:(v,t)=>Math.round(100*v)+(t?'%':' %'),color:'var(--s1)',unit:'share flagged'});"),
            dict(id='g', title='Two processing runs agree', sub='global area with a detected disturbance, Mha per year',
                 js="const B=D.bench;WAC.line(el,{x:B.rep_years,series:[{name:'Release run',values:B.rep_a,color:'var(--s1)'},{name:'Earlier run',values:B.rep_b,color:'var(--s2)',dash:true}],fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)+' Mha'),prov:[2024,2025],zero:true,h:200});"),
            dict(id='h', title='Disturbance against the 30 m Almanac', sub='contiguous U.S.', pending=PENDING_30M),
        ],
        ev=dict(
            ext_s=[f"{B['groups']['ALL']['prec']:.0%} of mapped forest losses coincide with Landsat loss, {B['groups']['ALL']['lift']:.0f}× the chance rate [b]",
                   f"{B['groups']['ALL']['rc25']:.0%} of Landsat losses of 25 points or more are detected; {B['recall']['event'][3]:.0%} of losses over half the cell [c]",
                   f"{B['groups']['ALL']['pm1']:.0%} of matched events are dated within a year",
                   f"{B['tmf_all']:.0%} of tropical deforestation is detected [e]", 'Stand-replacing forest fire is detected in 83–94 % of cases outside the tropics'],
            ext_w=[f"Loss size is under-estimated: mapped losses run about {B['groups']['ALL']['slope']:.2f} of Landsat's, and summed loss is {B['groups']['ALL']['sumvh']:.2f} of Hansen's in the same cells",
                   f"Small losses are mostly missed: {B['recall']['event'][0]:.0%} of 5–10-point losses are detected [c]",
                   f"Dry tropical forest matches less often ({B['groups']['dry tropics']['prec']:.0%}) and drifts later in the record [b, d]",
                   'Understory fire (7–25 %) and most savanna and grassland fire are not detected; 12 % of MODIS burned cells carry a detected disturbance',
                   f"Africa's tropical deforestation is detected less often ({B['tmf']['Africa']:.0%}) [e]"],
            int_s=[f"Two full processing runs agree cell by cell (r ≥ {int(B['rep_r_min'] * 100) / 100:.2f}) and in global totals (within {B['rep_tot_maxpct']:.1f} %) [g]",
                   'Agreement with Landsat is steady across 2004–10, 2011–16 and 2017–22 in the moist tropics, temperate and boreal zones [d]'],
            int_w=['About 60 % of the area with a detected disturbance falls in cells under 10 % tree cover, where rain and cropping swings register as abrupt change; use the loss layers or tree cover to isolate forest',
                   "Detected events tend to fall a year earlier than Landsat's loss year"],
            crx_s=['In California the 500 m record flags 81 % of severely burned cells, against 88 % for MODIS burned area and 94 % for the Almanac\'s 30 m record [f]',
                   'The reference maps come from Landsat, a different sensor, so agreement is not shared error'],
            crx_w=['At 500 m a cell mixes cleared and intact land, so partial clearing reads as a smaller loss than at 30 m'],
        ),
        spec=[('Layers', '<code>Disturbance_Occurrence</code>, <code>Disturbance_TreeFrac</code>, <code>Disturbance_AGB</code> and their cumulative windows'),
              ('Event definition', 'A mapped tree-cover loss of 10 percentage points or more in a year'),
              ('Forest test domain', '26 MODIS tiles; cells with ≥ 30 % tree cover in 2003–05; 2004–2022; moist tropics, dry tropics, temperate, boreal'),
              ('Hansen Global Forest Change', 'Hansen et al. (2013), annual updates; loss within a year of the mapped event'),
              ('JRC Tropical Moist Forest', 'Vancutsem et al. (2021); cells at least half deforested in a year'),
              ('MODIS burned area', 'MCD64A1, Collection 6.1'), ('California fire perimeters', 'CAL FIRE FRAP; cells 75–100 % burned')],
    ))
    # ---------------------------------------------------------------- carbon
    P.append(dict(
        slug='global-carbon', name='Photosynthesis (GPP)', layer='Carbon_GPP',
        one='Global photosynthesis sits inside the range of published estimates and about 15 % above MODIS MOD17. The excess is '
            'concentrated in seasonally dry savannas.',
        hi='The global total; agreement with MOD17 across most temperate and boreal land',
        lo='Savannas and drylands; the trend over the record',
        intro='Global GPP was compared with published global estimates and, cell by cell, with the MODIS GPP product (MOD17) on the '
              'cells where both exist, summarized by MODIS tile and by latitude band.',
        maps=[dict(name='gpp_mean', capt='Photosynthesis · Global', when='2003–2023 mean', scale='olive', lo='0', hi='3,000 g C/m²/yr',
                   unit='gross primary production', alt='Map of mean gross primary production')],
        panels=[
            dict(id='b', title='Global GPP against published estimates', sub='Pg C per year',
                 js="WAC.range(el,{rows:" + _rows(gpp_rows) + ",fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1),unit:'Pg C/yr'});"),
            dict(id='c', title='Ratio to MOD17 by MODIS tile, 2020', sub='this dataset ÷ MOD17 on common cells; blue lower, red higher',
                 js="WAC.tiles(el,{cells:D.tiles.gpp['2020'],lo:0.5,hi:2,wfmt:w=>'MOD17 '+w.toFixed(2)+' Pg C on common cells'});"),
            dict(id='d', title='The same by latitude band, 2020', sub='Pg C per year on common cells',
                 js="const T=D.tiles.gpp_band_2020;WAC.group(el,{groups:T.map(t=>t.band),fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1)+' Pg C',"
                    "series:[{name:'MODIS MOD17',values:T.map(t=>t.mod17),color:'var(--s2)'},{name:'This dataset',values:T.map(t=>t.ours),color:'var(--s1)'}]});"),
            dict(id='e', title='Global GPP over the record', sub='Pg C per year · trend: use with caution',
                 js="WAC.line(el,{x:D.years,series:[{name:'GPP',values:D.gpp_pgc,color:'var(--olive)'}],fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)+' Pg C'),prov:[2024,2025],h:200});"),
            dict(id='f', title='GPP against the 30 m Almanac', sub='contiguous U.S.', pending=PENDING_30M),
        ],
        ev=dict(
            ext_s=[f"{min(gpp):.0f}–{max(gpp):.0f} Pg C a year over 2003–2025, inside the 112–169 range of published estimates [b]"],
            ext_w=[f"The rise over the record (+{(gpp[yrs.index(2023)] / gpp[0] - 1) * 100:.0f} % from 2003 to 2023) is partly drift in the aging MODIS sensors [e]"],
            int_s=['The same carbon model gives the same GPP from 30 m and 500 m vegetation records when it is given the same inputs'],
            int_w=['On MODIS inputs, GPP runs about 14 % above the same model on Landsat inputs, mostly in open vegetation'],
            crx_s=[f"{g['2010']['ratio']:.2f}–{g['2020']['ratio']:.2f} × MOD17 on common cells, and close to it across much of the temperate and boreal zone [c, d]"],
            crx_w=['2–3 × MOD17 in Sahel and other savanna tiles (' + ', '.join(f"h{c[0]:02d}v{c[1]:02d} {c[2]:.1f}×" for c in sav[:4]) + ') [c]',
                   f"{g['fill_2020']} Pg C a year falls on cells where MOD17 has no value, mostly drylands"],
        ),
        spec=[('Layer', '<code>Carbon_GPP</code>'), ('MODIS MOD17', 'Gross primary production, Collection 6.1, annual, on cells where both products have a value; tiles with at least 0.05 Pg C shown'),
              ('Published estimates', 'Beer et al. 2010; Jung et al. 2011; Anav et al. 2015; Badgley et al. 2019; Welp et al. 2011')],
    ))
    # ---------------------------------------------------------------- water
    P.append(dict(
        slug='global-water', name='Water', layer='WaterFlux_AET_* · WaterFlux_Runoff · WaterFlux_Soilmoisture',
        one='Global evapotranspiration lands inside the range of independent water budgets and within a few percent of GLEAM and '
            'MOD16. Runoff runs a little below river discharge to the ocean.',
        hi='Global evapotranspiration and runoff totals; evapotranspiration by latitude across the tropics and mid-latitudes',
        lo='The far south and high, cold land; savannas; soil moisture (not benchmarked)',
        intro='Global evapotranspiration was compared with independent global budgets and products (GLEAM, MOD16, FLUXCOM and others), '
              'by latitude band and by MODIS tile; runoff with river discharge to the ocean and with the gauge-based G-RUN reconstruction.',
        maps=[dict(name='aet_mean', capt='Evapotranspiration · Global', when='2003–2023 mean', scale='blue', lo='0', hi='1,400 mm/yr',
                   unit='evapotranspiration, observed precipitation', alt='Map of mean evapotranspiration'),
              dict(name='ro_mean', capt='Runoff · Global', when='2003–2023 mean', scale='blue', lo='0', hi='1,500 mm/yr',
                   unit='water leaving the rooting zone', alt='Map of mean runoff')],
        panels=[
            dict(id='b', title='Global evapotranspiration against independent estimates', sub='thousand km³ per year',
                 js="WAC.range(el,{rows:" + _rows(et_rows) + ",fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(1),unit:'thousand km³/yr',min:60});"),
            dict(id='c', title='Evapotranspiration by latitude band against GLEAM, 2010', sub='thousand km³ per year',
                 js="const T=D.water.gleam_band;WAC.group(el,{groups:T.map(t=>t.band),fmt:(v,t)=>t?Math.round(v)+'':v.toFixed(2),"
                    "series:[{name:'GLEAM v4.2a',values:T.map(t=>t.gleam),color:'var(--s2)'},{name:'This dataset',values:T.map(t=>t.ours),color:'var(--s1)'}]});"),
            dict(id='d', title='Ratio to MOD16 by MODIS tile, 2010', sub='this dataset ÷ MOD16 on common cells; blue lower, red higher',
                 js="WAC.tiles(el,{cells:D.tiles.aet['2010'],lo:0.5,hi:2,wfmt:w=>'MOD16 '+Math.round(w)+' km³ on common cells'});"),
            dict(id='e', title='Global runoff against river discharge to the ocean', sub='thousand km³ per year',
                 js="WAC.line(el,{x:D.years,series:[{name:'Runoff',values:D.runoff_tkm3,color:'var(--s1)'}],refs:[{value:37.3,label:'River discharge to the ocean, 37.3 (Dai & Trenberth 2002)'}],fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)),prov:[2024,2025],zero:true,h:210});"),
            dict(id='f', title='Runoff against the G-RUN gauge-based reconstruction', sub=f"thousand km³ per year on common land ({rf['grun_area_mkm2']} million km²)",
                 js="const F=D.refs;WAC.line(el,{x:F.grun_years,series:[{name:'G-RUN',values:F.grun_ref_tkm3,color:'var(--s2)'},{name:'This dataset',values:F.grun_ours_tkm3,color:'var(--s1)'}],"
                    "fmt:(v,t)=>v==null?'':(t?Math.round(v):v.toFixed(1)),zero:true,h:210});"),
            dict(id='g', title='The same by region, 2003–2019 mean', sub='thousand km³ per year on common land',
                 js="const R=D.refs.grun_region,K=" + repr(list(REG)) + ",N=" + repr(list(REG.values())) + ";"
                    "WAC.group(el,{groups:N.map(n=>n.replace(' (excl. Russia)','')),fmt:(v,t)=>t?(Math.round(v*10)/10)+'':v.toFixed(2),"
                    "series:[{name:'G-RUN',values:K.map(k=>R[k][1]),color:'var(--s2)'},{name:'This dataset',values:K.map(k=>R[k][0]),color:'var(--s1)'}]});"),
            dict(id='h', title='Evapotranspiration and runoff against the 30 m Almanac', sub='contiguous U.S.', pending=PENDING_30M),
        ],
        ev=dict(
            ext_s=[f"Evapotranspiration of {min(aet):.1f}–{max(aet):.1f} thousand km³ a year over 2003–2023, inside the 62.8–75.6 spread of independent estimates and close to land water-budget values [b]",
                   f"Runoff averages {sum(ro) / len(ro):.1f} thousand km³ a year against 37.3 for river discharge to the ocean [e]",
                   f"Runoff follows the gauge-based G-RUN reconstruction year to year (r {rf['grun_anom_r']:.2f} for anomalies) and place to place (r {rf['grun_cell']['r']:.2f} at 0.5°) [f]"],
            ext_w=[f"Runoff runs about {gap:.0f} % below river discharge on average [e], and {grun_gap:.0f} % below G-RUN on common land [f]",
                   f"Runoff in Russia and Africa is about {abs(gr['Russia'][0] / gr['Russia'][1] - 1) * 100:.0f} % and {abs(gr['Africa'][0] / gr['Africa'][1] - 1) * 100:.0f} % below G-RUN [g]",
                   'Evapotranspiration in the far south (40–60° S) is 0.58–0.77 of GLEAM [c]'],
            int_s=[f"Evapotranspiration holds nearly constant ({min(aet):.1f}–{max(aet):.1f}) while runoff swings with rainfall ({min(ro):.0f}–{max(ro):.0f}), as expected when rainfall drives the year-to-year signal [e]"],
            int_w=['Soil moisture drifts over the record and is not benchmarked'],
            crx_s=[f"Within about 1 % of MOD16 on common cells ({w['totals']['2010']['mod16_ratio']:.2f} in 2010, {w['totals']['2020']['mod16_ratio']:.2f} in 2020) and "
                   f"{w['totals']['2010']['aet'] / w['totals']['2010']['gleam']:.2f}–{w['totals']['2020']['aet'] / w['totals']['2020']['gleam']:.2f} of GLEAM globally [c, d]"],
            crx_w=['Savanna tiles run 1.8–2.7 × MOD16, and high, cold tiles (Tibet) about 0.4–0.6 × [d]'],
        ),
        spec=[('Layers', '<code>WaterFlux_AET_ObservedPrecip</code>, <code>WaterFlux_Runoff</code>; <code>WaterFlux_AET_FixedPrecip</code>, <code>WaterFlux_Soilmoisture</code> and <code>WaterFlux_MaxDSD</code> are not benchmarked here'),
              ('GLEAM', 'v4.2a, all land, 2010 and 2020'), ('MODIS MOD16', 'MOD16A3GF, on cells where both products have a value'),
              ('Independent estimates', ctx), ('River discharge', 'Dai & Trenberth (2002), discharge to the ocean'),
              ('G-RUN', 'G-RUN ENSEMBLE 1.0 (Ghiggi et al. 2021), ensemble median, 0.5°, monthly to 2019; compared on 0.5° cells at least 80 % covered by this dataset and summed over the same land')],
    ))
    return P


def _rows(rows):
    import json
    return json.dumps([dict(label=l, lo=round(lo, 2), hi=round(hi, 2), note=n, hl=h) for l, lo, hi, n, h in rows], ensure_ascii=False)


COMPARE = dict(
    slug='global-compare', name='The 30 m and 500 m products compared', layer='All layers both products carry',
    one='How the global 500 m product compares with the 30 m Almanac where both exist: the contiguous U.S. and California.',
    status='In preparation: this section is built when the CONUS 2027.0 30 m release is out.',
    plan=['Levels: each shared layer aggregated to the 500 m grid, mapped side by side and as a difference, with scatter by land cover',
          'Change: 2010 to 2020 and 2020 to 2024 over the contiguous U.S., and annual trends over California',
          'Disturbance: where and when each product finds abrupt loss, and how large',
          'Carbon and water: GPP, evapotranspiration and runoff from the same carbon and water-balance model on Landsat and MODIS inputs'],
    built_in=['Canopy height: the 500 m layer is a canopy top height; the 30 m layer is an areal mean that includes gaps. Over the contiguous U.S. the 500 m height runs about 5 m higher by definition',
              'Biomass: the 500 m layer follows GEDI, whose biomass runs about 19 % above the 30 m Almanac over the contiguous U.S.',
              'Years: calendar years at 500 m, water years (October–September) at 30 m',
              'Sensors: MODIS at 500 m, Landsat at 30 m'],
    prelim=['In California, the 500 m record flags 81 % of severely burned forest cells, against 94 % for the 30 m record (disturbance page, panel f)'],
)
