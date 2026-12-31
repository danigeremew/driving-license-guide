"""Pictures drawn for the slides (tools/draw_slides.py): which one goes with which text.

lesson → "section.unit picture picture …". A unit is a heading's text up to the next heading or animation, counted
within its section. A unit that needs several slides takes its pictures in turn; name@7 puts the picture beside the seventh line of a long list."""
_TEXT = {
 '1.1': ['1.1 three-signs'],
 '1.3': ['2.1 priority'],
 '2.1': ['1.1 road-lines', '2.1 line-groups'],
 '2.2': ['1.1 traffic', '2.3 light-cycle', '2.4 flash-red'],
 '2.3': ['1.1 town-road road-map', '1.2 fifty', '2.1 town-road@1 hospital@4 bus-stop@5 railway@7 refuel@12 line-groups@13 bridge@16 abreast@17 double-park@20 road-lines@22', '3.1 no-left', '4.1 ambulance-go', '5.1 horn', '6.1 refuel', '7.1 repair', '8.1 dip-beams', '9.1 load', '10.1 tow'],
 '2.4': ['1.1 law', '2.1 injury'],
 '3.1': ['1.1 study', '2.1 cooperate yield-walk', '3.1 ready', '3.2 goal', '3.3 senses', '3.4 attention', '4.1 influences body-mind'],
 '3.2': ['1.1 licence', '2.1 shield', '3.1 rest@3 weather@10 yield-walk@13 fifty@16 shield@21', '4.1 three-kinds', '5.1 values'],
 '3.3': ['1.1 drink', '2.1 weave', '3.1 taxi', '4.1 myth', '5.1 breath', '6.1 call-police'],
 '3.4': ['1.2 angry', '1.3 quarrel', '2.1 calm', '3.1 stages', '3.2 courtesy cooperate', '4.1 crash'],
 '4.1': ['1.1 car-parts', '2.1 engine-run', '2.2 boost', '3.1 engine-layers', '3.2 valves', '3.3 cam', '3.4 crank-piston', '3.5 crankshaft', '4.1 fuels', '5.1 care-engine', '6.1 weak', '6.2 smokes'],
 '4.2': ['1.1 helpers', '2.1 fuel-line', '2.2 petrol-parts', '2.3 mixture', '2.5 injector', '3.1 clean-fuel'],
 '4.3': ['1.1 heat-share', '1.2 fins', '1.3 radiator water-pump thermostat', '2.1 too-hot', '3.1 hood-open', '4.1 pour-water radiator', '5.1 oiled-gears', '5.2 oil-parts'],
 '5.1': ['1.1 four-electric', '2.2 spark-plug wires', '2.3 wires', '3.1 key-turn', '3.2 battery-pic', '3.5 battery-care', '4.1 alternator', '4.2 belt', '5.1 lamps', '5.3 change-bulb'],
 '5.2': ['1.1 engine-run', '2.1 plates', '2.2 grind', '3.1 three-gears', '3.2 shifter', '3.3 auto-lever', '3.4 mud', '4.1 propshaft', '6.1 axle', '7.1 grease pedals'],
 '5.3': ['1.1 chassis', '1.2 cockpit', '2.1 steer', '2.2 rack', '2.3 hydraulic', '2.4 pull-side', '3.1 braking', '3.2 foot-brake', '3.3 drum', '3.5 skid', '3.6 foot-brake', '3.7 downhill', '3.10 brake-fluid'],
 '5.4': ['1.1 springs bumpy', '2.1 tyre-big', '2.2 pump-tyre', '3.1 body-shell', '3.2 door-check'],
}
ART = {lid: {e.split()[0]: ['sl-' + n for n in e.split()[1:]] for e in rows} for lid, rows in _TEXT.items()}
