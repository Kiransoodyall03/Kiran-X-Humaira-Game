extends RefCounted
## Who lives where in the Common ring, and what of theirs hangs, leans and grows on the house (looks only). place_common.gd puts it up.

## building -> [household, on the slope [piece, side, along the ridge], on the ridge [piece, along it], on a wall [piece, wall, along it]].
## Side +1 = the +x slope, or +z where the ridge runs along x. A wall is seen from outside: along it = to the right.
const HOMES := {
	"E_HouseLong_00": ["leaning", [["roof_poles", 1, 3.6], ["roof_slump", -1, 1.4]], [["ridge_turf", 3.6], ["ridge_vent", -3.6]], [["eave_bundles", "+z", -1.3], ["shutter", "+z", 1.3], ["eave_rags", "-x", 3.4]]],
	"E_HouseLong_01": ["hoarder", [["roof_straw", 1, -2.1], ["roof_mat", -1, 3.6]], [], [["shutter", "-x", -3.2], ["props", "-x", 3.5], ["eave_rags", "-x", 0.6]]],
	"E_HouseLong_02": ["cook", [["roof_slump", -1, 0.0]], [["ridge_vent", 3.6]], [["shelf", "+z", -1.3], ["awning", "+z", -1.3], ["eave_bundles", "+z", 1.3], ["eave_rags", "-x", 3.4]]],
	"E_HouseLong_03": ["leaning", [["roof_straw", 1, -3.6], ["roof_mat", 1, 3.6]], [], [["shutter", "-z", -1.3], ["props", "-z", 1.3], ["eave_rags", "+x", 3.4]]],
	"E_HouseLong_04": ["drinker", [["roof_poles", 1, 3.6], ["roof_slump", -1, 0.1]], [["ridge_vent", 3.6]], [["eave_fish", "+z", -1.3], ["shelf", "+z", 1.3], ["eave_rags", "-x", 2.9]]],
	"E_HouseMidCorner_00": ["sweeper", [["roof_straw", 1, -0.9]], [["ridge_vent", 0.0]], [["swept", "-x", 0.0]]],
	"E_HouseMidCorner_02": ["gourds", [["roof_grass", -1, -0.9]], [], [["eave_gourds", "-x", 0.0], ["shelf", "+z", -2.65]]],
	"E_HouseMidHood_01": ["newlyweds", [["roof_straw", -1, -1.8]], [["ridge_vent", 0.0]], [["swept", "-z", -1.9], ["eave_gourds", "-z", 1.9]]],
	"E_HouseSmallGrass_00": ["hoarder", [["roof_mat", -1, -1.45], ["roof_poles", -1, 1.35]], [["ridge_worn", 0.0]], [["hoard", "+z", -1.95], ["shutter", "+z", 1.95], ["awning", "+z", 1.95], ["hoard", "+x", 1.2], ["eave_rags", "-x", 0.0]]],
	"E_HouseSmallGrass_01": ["gourds", [["roof_grass", -1, 1.3]], [], [["eave_gourds", "+x", 1.2], ["shelf", "+z", -1.95]]],
	"E_HouseSmallGrass_02": ["sweeper", [["roof_straw", 1, -1.3]], [], [["swept", "+z", -1.95]]],
	"E_HouseSmallLow_00": ["gourds", [["roof_grass", 1, -1.3]], [], [["eave_gourds", "+x", 0.7], ["shelf", "+z", -1.95]]],
	"E_HouseSmallLow_01": ["carver", [["roof_poles", 1, 1.35]], [["ridge_vent", 1.5]], [["tools", "+z", -1.95], ["shelf", "+z", 1.95]]],
	"E_HouseSmallOld_01": ["carver", [["roof_poles", -1, -1.35]], [["ridge_vent", -1.5]], [["tools", "+z", -1.95], ["shelf", "+z", 1.95], ["awning", "+z", 1.95]]],
	"E_HouseSmallOld_02": ["drinker", [["roof_mat", -1, 1.45]], [["ridge_turf", 1.5]], [["shelf", "+z", -1.95], ["props", "+z", 1.95], ["eave_rags", "-x", 0.0]]],
	"E_HouseSmallTall_00": ["newlyweds", [["roof_straw", 1, 1.3]], [["ridge_vent", 1.5]], [["swept", "+z", 1.95], ["eave_gourds", "-x", -1.2]]],
	"E_HouseSmall_01": ["drinker", [["roof_mat", 1, 1.45]], [["ridge_turf", 1.5]], [["shelf", "+z", -1.95], ["props", "+z", 1.95], ["eave_rags", "-x", 0.0]]],
	"E_HouseMidCorner_01": ["sweeper", [["roof_straw", 1, 0.9]], [], [["swept", "-z", -1.2]]],
	"E_HouseSmallGrass_03": ["widow", [["roof_grass", 1, 1.3]], [["ridge_turf", 1.5]], [["tools", "+z", -1.95], ["shutter", "+z", 1.95]]],
	"E_HouseMidHood_00": ["cook", [], [["ridge_vent", 1.5]], [["shelf", "-z", -1.9], ["eave_bundles", "-z", 1.9]]],
	"E_HouseMidLean_00": ["carver", [["roof_poles", -1, 1.3]], [["ridge_vent", 1.5]], [["tools", "-x", -1.5], ["shelf", "-z", -1.9], ["awning", "-z", -1.9]]],
	"E_HouseSmallOld_00": ["empty", [], [], []],
	"E_HouseSmallSideTall_00": ["sweeper", [["roof_straw", -1, -1.3]], [], [["swept", "+x", -1.2]]],
	"E_HouseSmallSideTall_01": ["gourds", [["roof_grass", 1, 1.3]], [], [["eave_gourds", "+x", -1.2]]],
	"E_HouseSmallSide_00": ["bigfamily", [["roof_mat", -1, 1.45]], [["ridge_vent", 1.5]], [["eave_bundles", "+x", -1.2], ["shutter", "-z", -1.5], ["eave_gourds", "-z", 1.5]]],
	"E_HouseSmallSide_01": ["newlyweds", [["roof_straw", -1, -1.3]], [["ridge_vent", -1.5]], [["swept", "+x", -1.2], ["eave_gourds", "-z", -1.5]]],
	"E_HouseSmallSide_02": ["leaning", [["roof_grass", -1, 1.35], ["roof_grass", -1, -1.35]], [["ridge_turf", 1.5], ["ridge_turf", -1.5]], [["shutter", "+x", -1.2], ["eave_rags", "-x", 0.0]]],
	"E_HouseSmall_00": ["sweeper", [["roof_straw", -1, -1.3]], [], [["swept", "+z", -1.95]]],
	"W_HouseMidHood_00": ["cook", [], [["ridge_vent", 1.5]], [["shelf", "-z", -1.9], ["eave_bundles", "-z", 1.9]]],
	"W_HouseSmallSideTall_00": ["leaning", [["roof_grass", 1, -1.35], ["roof_mat", -1, -1.45]], [["ridge_worn", 0.0]], [["props", "+x", -1.2], ["shutter", "-x", -1.2]]],
	"W_HouseSmallSideTall_01": ["hoarder", [["roof_mat", -1, 1.45], ["roof_poles", -1, -1.35]], [["ridge_worn", 0.0]], [["hoard", "+x", -1.2], ["eave_rags", "-x", 0.0]]],
	"W_HouseSmallSideTall_02": ["mender", [["roof_straw", -1, -1.35], ["roof_mat", -1, 1.45]], [], [["shutter", "+x", -1.2], ["props", "+z", 1.3]]],
	"W_HouseSmallSide_00": ["fisher", [["roof_poles", 1, 1.35]], [], [["eave_fish", "+x", -1.2], ["shelf", "-x", -1.2]]],
	"W_HouseSmallSide_01": ["hoarder", [["roof_mat", 1, -1.45], ["roof_poles", 1, 1.35]], [["ridge_worn", 0.0]], [["hoard", "+x", -1.2], ["shutter", "-z", -1.5], ["awning", "-z", -1.5], ["hoard", "-z", 1.5], ["eave_rags", "-x", 0.6]]],
	"W_HouseSmallSide_02": ["newlyweds", [["roof_straw", -1, 1.3]], [["ridge_vent", 1.5]], [["swept", "+x", -1.2], ["eave_gourds", "-x", 1.2]]],
	"W_HouseSmallSide_03": ["sweeper", [["roof_straw", -1, -1.3]], [], [["swept", "+x", -1.2]]],
	"W_HouseSmallSide_04": ["gourds", [["roof_grass", 1, 1.3]], [], [["eave_gourds", "+x", -1.2]]],
	"W_HouseSmallSide_05": ["fieldhand", [["roof_poles", -1, -1.35]], [["ridge_turf", -1.5]], [["eave_bundles", "+x", -1.2], ["shutter", "+z", 1.3]]],
	"W_HouseSmallTall_00": ["leaning", [["roof_grass", 1, 1.35], ["roof_mat", -1, -1.45]], [["ridge_turf", 1.5]], [["props", "+z", -1.95], ["shutter", "+z", 1.95], ["eave_rags", "-x", 0.0]]],
	"W_HouseSmall_00": ["bigfamily", [["roof_mat", 1, -1.45]], [["ridge_vent", -1.5]], [["eave_bundles", "+z", -1.95], ["shutter", "+z", 1.95], ["eave_gourds", "+x", 0.7]]],
	"W_RiverHouseNet_00": ["mender", [["roof_mat", 1, 0.0]], [], []],
	"W_RiverHouseNet_01": ["gourds", [["roof_grass", 1, 0.0]], [], []],
	"W_RiverHouseReed_00": ["fieldhand", [["roof_poles", 1, 0.0]], [], []],
	"W_RiverHouse_00": ["fisher", [["roof_poles", 1, 0.0]], [], []],
	"W_HouseSmallGrass_00": ["widow", [["roof_grass", -1, -1.3]], [["ridge_turf", -1.5]], [["tools", "+z", 1.95], ["shutter", "+z", -1.95]]],
	"W_HouseSmallGrass_01": ["widow", [["roof_grass", 1, 1.3]], [["ridge_turf", 1.5]], [["tools", "+z", -1.95], ["shutter", "+z", 1.95]]],
	"W_HouseSmallLow_00": ["fisher", [["roof_poles", -1, -1.35]], [], [["eave_fish", "+z", -1.95], ["shelf", "+x", 0.7]]],
	"W_HouseSmallOld_00": ["empty", [], [], []],
	"W_HouseSmallSideTall_03": ["leaning", [["roof_grass", 1, 1.35], ["roof_mat", 1, -1.45]], [["ridge_turf", 1.5]], [["props", "+x", -1.2], ["shutter", "+z", 1.3], ["eave_rags", "-x", 0.0]]],
	"W_HouseSmallSideTall_04": ["bigfamily", [["roof_mat", -1, -1.45]], [["ridge_vent", -1.5]], [["eave_bundles", "+x", -1.2]]],
	"W_HouseSmallSide_06": ["mender", [["roof_straw", 1, 1.35], ["roof_mat", 1, -1.45]], [], [["shutter", "+x", -1.2], ["props", "-x", -1.2]]],
	"W_HouseSmallSide_07": ["fieldhand", [["roof_poles", -1, -1.35]], [["ridge_turf", -1.5]], [["eave_bundles", "+x", -1.2], ["shutter", "+z", 1.3]]],
	"W_HouseSmallSide_08": ["bigfamily", [["roof_mat", -1, 1.45]], [["ridge_vent", 1.5]], [["eave_bundles", "+x", -1.2], ["eave_gourds", "-x", -1.2]]],
	"W_HouseSmallSide_09": ["leaning", [["roof_grass", 1, -1.35], ["roof_grass", 1, 1.35]], [["ridge_turf", -1.5], ["ridge_turf", 1.5]], [["shutter", "+x", -1.2], ["eave_rags", "-x", 0.0]]],
	"W_HouseSmallTall_01": ["newlyweds", [["roof_straw", 1, 1.0]], [["ridge_vent", -1.5]], [["swept", "+z", -1.95], ["eave_gourds", "+x", 0.7]]],
	"W_HouseSmallOld_01": ["drinker", [["roof_mat", -1, 1.45]], [["ridge_worn", 0.0]], [["shelf", "+z", -1.95], ["props", "+z", 1.95], ["eave_rags", "-x", 0.0]]],
	"E_Storehouse_01": ["store", [["roof_grass", -1, 0.9]], [], []],
	"E_Storehouse_05": ["store", [["roof_grass", 1, 0.9]], [], []],
	"E_Storehouse_10": ["store", [["roof_grass", 1, 0.9]], [], []],
	"W_Storehouse_00": ["store", [["roof_grass", 1, 0.9]], [], []],
	"E_Storehouse_02": ["store", [], [["ridge_turf", 0.0]], []],
	"E_Storehouse_08": ["store", [], [["ridge_turf", 0.0]], []],
	"W_Storehouse_01": ["store", [], [["ridge_turf", 0.0]], []],
	"E_Storehouse_12": ["store", [["roof_hole", 1, 0.0]], [], []],
	"W_Storehouse_02": ["store", [["roof_hole", 1, 0.0]], [], []],
	"E_Storehouse_03": ["store", [["roof_poles", 1, 0.0]], [], []],
	"E_Storehouse_06": ["store", [["roof_poles", 1, 0.0]], [], []],
}
const SWEPT: Array[String] = ["sweeper", "newlyweds"] ## no weeds at their walls
const RUN_DOWN: Array[String] = ["hoarder", "drinker", "leaning", "empty"] ## weeds grown tall
## Kind -> [ridge runs along x, half span, eave, ridge, half x of the walls, half z, height of the model]. The first name a scene begins with counts.
const FRAMES := {
	"house_small_tall": [false, 3.5, 2.86, 5.28, 3.0, 2.5, 1.1], "house_small_side_tall": [false, 3.5, 2.86, 5.28, 3.0, 2.5, 1.1],
	"house_small_low": [false, 3.5, 2.34, 4.32, 3.0, 2.5, 0.9], "house_small": [false, 3.5, 2.6, 4.8, 3.0, 2.5, 1.0], "house_long": [false, 3.0, 2.6, 4.8, 2.5, 5.0, 1.0],
	"house_mid_lean": [false, 3.75, 2.85, 5.45, 3.25, 3.0, 1.0], "house_mid_hood": [true, 3.5, 2.85, 5.45, 3.5, 3.0, 1.0], "house_mid_corner": [true, 3.25, 2.85, 5.45, 3.5, 2.75, 1.0],
	"storehouse": [false, 3.2, 3.6, 6.2, 2.5, 2.0, 1.0], "river_house": [false, 2.45, 2.4, 4.1, 1.95, 1.95, 1.0],
}
const WALLS := {"+z": 0.0, "+x": PI / 2, "-z": PI, "-x": -PI / 2}


static func frame(kind: String) -> Array:
	for start: String in FRAMES:
		if kind.begins_with(start):
			return FRAMES[start]
	return []


## The pieces for roofs are modelled 1 m up, out of the shaders' dark foot: DOWN takes that off again.
static func on_slope(f: Array, side: float, t: float) -> Transform3D:
	var up: float = 0.5 if f[1] < 2.6 else 0.42 # how far up the slope its middle lies
	var pitch: float = atan2(f[3] - f[2], f[1])
	var flat: Vector3 = Vector3(0, 0, side) if f[0] else Vector3(side, 0, 0)
	var down: Vector3 = flat * cos(pitch) + Vector3.DOWN * sin(pitch)
	var out: Vector3 = flat * sin(pitch) + Vector3.UP * cos(pitch)
	var at: Vector3 = flat * (f[1] as float) * (1.0 - up) + Vector3.UP * lerpf(f[2], f[3], up) + (Vector3(t, 0, 0) if f[0] else Vector3(0, 0, t))
	return Transform3D(Basis(out.cross(down), out, down), at).translated_local(Vector3.DOWN)


static func on_ridge(f: Array, t: float) -> Transform3D:
	var fit := Vector3(1.0, (f[3] - f[2]) / f[1] / 0.675, 1.0) # their sides fall 0.675 a metre
	var turn := Basis(Vector3.UP, 0.0 if f[0] else PI / 2)
	return Transform3D(turn * Basis.from_scale(fit), Vector3(t, f[3], 0) if f[0] else Vector3(0, f[3], t)).translated_local(Vector3.DOWN)


static func on_wall(f: Array, wall: String, t: float) -> Transform3D:
	var turn := Basis(Vector3.UP, WALLS[wall])
	return Transform3D(turn * Basis.from_scale(Vector3(1.0, f[6], 1.0)), turn * Vector3(t, 0.0, f[4] if wall.ends_with("x") else f[5]))
