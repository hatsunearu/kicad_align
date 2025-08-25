import pcbnew


def get_pad_footprint(pad):
    """Return the footprint object for a given pad across KiCad versions."""
    # Newer KiCad versions may expose a dedicated accessor
    if hasattr(pad, "GetParentAsFootprint"):
        fp = pad.GetParentAsFootprint()
        if fp is not None:
            return fp

    parent = pad.GetParent()
    # Older KiCad versions returned the footprint directly
    if hasattr(parent, "Reference"):
        return parent

    # Some versions return a BOARD_ITEM_CONTAINER; try casting via SWIG helper
    if hasattr(pcbnew, "Cast_to_FOOTPRINT"):
        try:
            fp = pcbnew.Cast_to_FOOTPRINT(parent)
            if fp is not None:
                return fp
        except Exception:
            pass

    raise AttributeError("Unable to obtain footprint from pad (API mismatch)")


def make_move_vector(dx, dy):
    """Create a move vector compatible with the current KiCad API."""
    if hasattr(pcbnew, "VECTOR2I"):
        return pcbnew.VECTOR2I(int(dx), int(dy))
    if hasattr(pcbnew, "wxPoint"):
        return pcbnew.wxPoint(int(dx), int(dy))
    raise TypeError("Unable to construct move vector: missing VECTOR2I/wxPoint in pcbnew")


class AlignHorizontal(pcbnew.ActionPlugin):
    def defaults(self):
        self.name = "Align Horizontal"
        self.category = "Modify PCB"
        self.description = "Moves a component such that the selected pin is horizontally aligned to a pin on another component"
    
    def Run(self):
        pcb = pcbnew.GetBoard()
        pads = [p for p in pcb.GetPads() if p.IsSelected()]
        if len(pads) != 2:
            raise ValueError("Must select only 2 pads")

        mods = [get_pad_footprint(p) for p in pads]
        # flag of whether or not the refence was selected
        mods_ref_sel = [m.Reference().IsSelected() for m in mods]

        # ref indicates which index serves as the reference module (aka, the one that doesn't move)
        if mods_ref_sel[0] and not mods_ref_sel[1]:
            ref, mov = 0, 1
            
        elif mods_ref_sel[1] and not mods_ref_sel[0]:
            ref, mov = 1, 0
        else:
            # Fallback: if no explicit reference text selected, default to first pad's module
            ref, mov = 0, 1

        ref_pos = pads[ref].GetPosition()
        mov_pos = pads[mov].GetPosition()

        delta_x = ref_pos.x - mov_pos.x
        delta_y = ref_pos.y - mov_pos.y

        mods[mov].Move(make_move_vector(0, delta_y))
        
        pcbnew.Refresh()


        
class AlignVertical(pcbnew.ActionPlugin):
    def defaults(self):
        self.name = "Align Vertical"
        self.category = "Modify PCB"
        self.description = "Moves a component such that the selected pin is vertically aligned to a pin on another component"

    def Run(self):
        pcb = pcbnew.GetBoard()
        pads = [p for p in pcb.GetPads() if p.IsSelected()]
        if len(pads) != 2:
            raise ValueError("Must select only 2 pads")

        mods = [get_pad_footprint(p) for p in pads]
        # flag of whether or not the refence was selected
        mods_ref_sel = [m.Reference().IsSelected() for m in mods]

        # ref indicates which index serves as the reference module (aka, the one that doesn't move)
        if mods_ref_sel[0] and not mods_ref_sel[1]:
            ref, mov = 0, 1
            
        elif mods_ref_sel[1] and not mods_ref_sel[0]:
            ref, mov = 1, 0
        else:
            # Fallback: if no explicit reference text selected, default to first pad's module
            ref, mov = 0, 1

        ref_pos = pads[ref].GetPosition()
        mov_pos = pads[mov].GetPosition()

        delta_x = ref_pos.x - mov_pos.x
        delta_y = ref_pos.y - mov_pos.y

        mods[mov].Move(make_move_vector(delta_x, 0))

        pcbnew.Refresh()
        
        
        

        


