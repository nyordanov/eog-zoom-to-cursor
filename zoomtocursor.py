# SPDX-License-Identifier: GPL-2.0-or-later

from gi.repository import GObject, Gio, Eog

def anchor_axis(adj, size, mouse, zoom):
	"""Unscaled image coordinate under the mouse along one axis."""
	scaled = adj.get_upper()
	left = (size - scaled) / 2 if scaled <= size else -adj.get_value()
	return min(max((mouse - left) / zoom, 0), scaled / zoom)

class ZoomToCursorPlugin(GObject.Object, Eog.WindowActivatable):
	window = GObject.property(type=Eog.Window)

	def __init__(self):
		GObject.Object.__init__(self)

	def do_activate(self):
		# eog binds 1, KP_1 and Ctrl+0 to win.zoom-normal (which always centres); swap in ours
		self.original = self.window.lookup_action('zoom-normal')
		action = Gio.SimpleAction.new('zoom-normal', None)
		action.connect('activate', self.zoom_normal_cb)
		self.window.remove_action('zoom-normal')
		self.window.add_action(action)

	def do_deactivate(self):
		self.window.remove_action('zoom-normal')
		self.window.add_action(self.original)

	def zoom_normal_cb(self, action, param):
		view = self.window.get_view()
		zoom = view.get_zoom()
		mx, my = view.get_pointer()
		width, height = view.get_allocated_width(), view.get_allocated_height()
		hadj, vadj = view.get_hadjustment(), view.get_vadjustment()

		inside = 0 <= mx < width and 0 <= my < height
		if inside:
			px = anchor_axis(hadj, width, mx, zoom)
			py = anchor_axis(vadj, height, my, zoom)

		view.set_zoom(1.0)

		# cursor outside the view: keep eog's centred zoom
		if inside and abs(zoom - 1.0) > 1e-6:
			hadj.set_value(px - mx)  # GtkAdjustment clamps to the scrollable range
			vadj.set_value(py - my)
