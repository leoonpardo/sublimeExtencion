import sublime
import sublime_plugin
import subprocess
import os
import tempfile
import json
import socket


myvar = 1  # variable global
start_line = 1  # variable global
buscar_mode = 1
viewport = 1
busca_view = 1

def update_status(view):
	"""Actualiza la barra de estado permanentemente."""
	if view:
		view.set_status("myvar_status", f"MODE = {myvar}")


class RunGitToolCommand(sublime_plugin.WindowCommand):
	def run(self):
		view = self.window.active_view()
		if not view or not view.file_name():
			sublime.message_dialog("No hay archivo abierto.")
			return

		# ruta del archivo actual
		file_path = view.file_name()
		folder = file_path.rsplit("/", 1)[0]

		# copiar al portapapeles
		sublime.set_clipboard(folder)
		sublime.status_message("Ruta copiada al portapapeles: " + folder)

		# comando para xterm
		cmd = [
			"xterm",
			"-bg","white",
			"-fg","black",
			"-fa","Monospace",
			"-fs","20",
			"-hold",
			"-e",
			"python3 /home/octopus/Documents/python_apps/gittool/main.py"
		]

		# ejecutar xterm
		subprocess.Popen(cmd)

class RecentFzfCommand(sublime_plugin.WindowCommand):
	def run(self):
		session_path = os.path.expanduser(
			"~/.config/sublime-text/Local/Session.sublime_session"
		)

		if not os.path.exists(session_path):
			sublime.error_message("No se encontró el archivo de sesión.")
			return

		with open(session_path, "r", encoding="utf-8") as f:
			data = json.load(f)

		recent_files = data.get("file_history", [])
		if not recent_files:
			sublime.error_message("No hay archivos recientes.")
			return

		temp_list = tempfile.NamedTemporaryFile(delete=False)
		list_path = temp_list.name
		temp_list.close()

		with open(list_path, "w", encoding="utf-8") as f:
			f.write("\n".join(recent_files))

		temp_out = tempfile.NamedTemporaryFile(delete=False)
		out_path = temp_out.name
		temp_out.close()

		# Ejecutar FZF dentro de xterm
		cmd = (
			f'xterm -fa "Monospace" -fs 20 -bg white -fg black '
			f'-e bash -c "fzf < \\"{list_path}\\" > \\"{out_path}\\""'
		)

		subprocess.call(cmd, shell=True)

		# Leer selección
		if os.path.exists(out_path):
			with open(out_path, "r", encoding="utf-8") as f:
				selected = f.read().strip()

			if selected:
				self.window.open_file(selected)


class OpenNnnPickCommand(sublime_plugin.WindowCommand):
	def run(self):
		view = self.window.active_view()
		file_path = view.file_name()

		if file_path:
			folder = os.path.dirname(file_path)
		else:
			folders = self.window.folders()
			folder = folders[0] if folders else "~"

		# archivo temporal para recibir resultado
		temp = tempfile.NamedTemporaryFile(delete=False)
		temp_path = temp.name
		temp.close()

		# abrir nnn en xterm, escribiendo selección en NNN_SEL
		cmd = (
			f'xterm -fa "Monospace" -fs 20 -bg white -fg black '
			f'-e bash -c "cd \\"{folder}\\" && nnn -p {temp_path}"'
		)

		subprocess.call(cmd, shell=True)

		# leer la selección
		if os.path.exists(temp_path):
			with open(temp_path, "r") as f:
				selected = f.read().strip()

			if selected:
				# si la selección es relativa al folder, resolver ruta completa
				if not os.path.isabs(selected):
					selected = os.path.join(folder, selected)

				self.window.open_file(selected)

class FzfCommand(sublime_plugin.WindowCommand):
	def run(self):
		view = self.window.active_view()
		folder = os.path.dirname(view.file_name())

		temp = tempfile.NamedTemporaryFile(delete=False)
		temp_path = temp.name
		temp.close()

		cmd = (
			f'xterm -fa "Monospace" -fs 20 -bg white -fg black '
			f'-e bash -c "cd \\"{folder}\\" && fzf > \\"{temp_path}\\""'
		)

		subprocess.call(cmd, shell=True)

		# Leer resultado
		with open(temp_path, "r") as f:
			result = f.read().strip()

		if result:
			self.window.open_file(os.path.join(folder, result))

class ToggleMyvarCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global buscar_mode
		global viewport

		if myvar == 1 :
			myvar = 0
		elif myvar == 0 and buscar_mode==2:
			# Cierra el panel de búsqueda
			self.view.window().run_command("hide_panel", {"cancel": True})
			buscar_mode = 1
			myvar = 1
			sublime.set_timeout(
				lambda: viewport.run_command(
					"move", {"by": "characters", "forward": True}
				),
				0
			)
		elif myvar  == 5 and buscar_mode==2:
			# Cierra el panel de búsqueda
			self.view.window().run_command("hide_panel", {"cancel": True})
			buscar_mode = 1
			myvar = 1
			sublime.set_timeout(
				lambda: viewport.run_command(
					"move", {"by": "characters", "forward": True}
				),
				0
			)


		elif myvar == 0 and buscar_mode==1:
			myvar = 1
			
		elif myvar == -2:
			# Cierra el panel de búsqueda
			self.view.run_command("move", {"by": "characters", "forward": True})
			myvar = 1
		else:
			myvar = 1

		window = sublime.active_window()
		view = window.active_view() if window else None
		update_status(view)

class NCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		for region in self.view.sel():
			pos = region.end()
			if myvar == 0 :
				self.view.insert(edit, pos, "n")
			elif myvar == 5:
				# Inserta 's'
				for region in self.view.sel():
					pos = region.end()
					self.view.insert(edit, pos, "8")

			elif myvar == -2:
			# Cierra el panel de búsqueda
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				self.view.run_command("find_under_expand")
				myvar = 2
			elif myvar == 1:
				self.view.run_command("find_under_expand")
				myvar = 2
				
		update_status(self.view)
class GCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "g")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "2")

		elif myvar == 3:
			self.view.window().run_command("recent_fzf")
			myvar = 1
		elif myvar == 4 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "\"\"")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0
			
		update_status(self.view)
class LCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "l")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "1")

		elif myvar == 3:
			self.view.window().run_command("fzf")
			myvar = 1
		elif myvar == 4 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "''")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0
			
		update_status(self.view)

class OCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's's
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "o")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "5")

		elif myvar == 2:  
			self.view.run_command("move", {"by": "lines", "forward": True, "extend": True})
		elif myvar == 3:
			self.view.window().run_command("open_nnn_pick")
			myvar = 1
		elif myvar == 1:  
			self.view.run_command("move", {"by": "lines", "forward": True})
		update_status(self.view)

class TCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "t")
		elif myvar == 4:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "*")
			myvar = 0

		elif myvar == 3:
			self.view.run_command("select_all")
			myvar = 2			
		update_status(self.view)

class ZCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "z")
				
		elif myvar == 1:
			self.view.run_command("move", {"by": "pages", "forward": True})
		elif myvar == 3:
			viewport_height = self.view.viewport_extent()[1]
			line_height = self.view.line_height()
			lines_per_page = int(viewport_height / line_height)
			half_page = max(1, lines_per_page // 2)

			# Mover cursor arriba
			self.view.run_command(
				"move", {"by": "lines", "forward": False, "amount": half_page}
			)

			# Scroll hacia arriba
			self.view.run_command("scroll_lines", {"amount": -half_page})

		update_status(self.view)
class CCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "c")
		elif myvar == 1:
		
			self.view.run_command("move", {"by": "pages", "forward": False})
		elif myvar == 3:
			viewport_height = self.view.viewport_extent()[1]

			# Altura de una línea
			line_height = self.view.line_height()

			# Líneas que caben en una página
			lines_per_page = int(viewport_height / line_height)

			# Media página
			half_page = max(1, lines_per_page // 2)

			# Mover el cursor media página abajo
			self.view.run_command(
				"move", {"by": "lines", "forward": True, "amount": half_page}
			)

			# Hacer scroll media página abajo (mantiene la vista alineada con el cursor)
			self.view.run_command("scroll_lines", {"amount": half_page})

			
		update_status(self.view)

class SCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global start_line
		global buscar_mode
		
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "s")
		if myvar == 4:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, ".")
			myvar = 0
		elif myvar == 1:
			self.view.run_command("save")

		elif myvar == 2 :
				view = self.view
				sel = view.sel()[0]
				row, col = view.rowcol(sel.begin())
				start_line = row + 1
				viewport  = self.view.window()
				self.view.window().run_command("show_panel", {
				"panel": "find",
				"reverse": False
				})
				self.view.window().run_command("left_delete")
				myvar = 0
				buscar_mode = 2
		
		update_status(self.view)
class RCommand(sublime_plugin.TextCommand):
	def run(self, edit):
	
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "r")
		elif myvar == 4:
			# Inserta 'd'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "()")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0 
		elif myvar == 3:
			self.view.run_command("move_to", {"to": "eol"})
			myvar = 1
		elif myvar == 1:
			self.view.run_command("cut")
		elif myvar == -2 or myvar == 2:
			self.view.run_command("copy")
			self.view.run_command("move", {"by": "characters", "forward": True})
			myvar = 1
			self.view.window().run_command("set_bufer_two")

		update_status(self.view)

class DCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global start_line

		if myvar == 0 :
			# Inserta 'd'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "d")
		elif myvar == 4:
			# Inserta 'd'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "=")
			myvar = 0

		elif myvar == 1:
			sublime.set_timeout(lambda: self.view.run_command("undo"), 0)
		elif myvar == 2:
				self.view.run_command("move", {"by": "characters", "forward": True})
				view = self.view
				sel = view.sel()[0]
				row, col = view.rowcol(sel.begin())
				line_number = row + 1
				# Líneas que quieres seleccionar
				end_line = line_number
				# Obtener posiciones (offsets)
				start_point = view.text_point(start_line - 1, 0)
				end_point = view.text_point(end_line, 0)
				# Crear región
				region = sublime.Region(start_point, end_point)
				# Reemplazar selección actual
				view.sel().clear()
				view.sel().add(region)
				# Mover scroll para que se vea
				view.show(region)

		update_status(self.view)
class ACommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "a")
		elif myvar == 4 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, ":")
				myvar = 0
		elif myvar == 3:
			self.view.run_command("move_to", {"to": "bol"})
			myvar = 1
		elif myvar == 1:
			sublime.set_timeout(lambda: self.view.run_command("redo"), 0)
		update_status(self.view)        

class VCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "v")
		elif myvar == 1:
			myvar = 3
		elif myvar == 2 :
			self.view.run_command("copy")
			self.view.run_command("move", {"by": "characters", "forward": True})
			myvar = 1
			self.view.window().run_command("set_bufer_master_pyqt")

			# Guarda el archivo88
		update_status(self.view)        
class HCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global buscar_mode
		global viewport
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "h")
		elif myvar == 3 :
			self.view.run_command("move_to", {"to": "eol"})
			myvar = 1
		elif myvar == 1 :
			# Guarda el archiv
			viewport  = self.view.window()
			self.view.window().run_command("show_panel", {
			"panel": "find",
			"reverse": False
			})
			self.view.window().run_command("left_delete")
			myvar = 0
			buscar_mode = 2
		update_status(self.view)        
class JCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar    
		global buscar_mode
		global viewport
		global buscar_view
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "j")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "3")
			
		elif myvar == 4 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "-")
				myvar = 0

		elif myvar == 1 :
			# Guarda el archiv
			viewport  = self.view.window()
			self.view.window().run_command("show_panel", {
			"panel": "find",
			"reverse": False
			})
			buscar_view = self.view.window()
			myvar = 0
			buscar_mode = 2
		
		update_status(self.view)        

class QCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "q")
		elif myvar == 2:  
			self.view.run_command("move", {"by": "characters", "forward": False, "extend": True})
		elif myvar == 1:  
			file_path = self.view.file_name()

			if file_path:
				folder = os.path.dirname(file_path)
				sublime.set_clipboard(folder)
				sublime.status_message("Carpeta copiada: ")
			else:
				sublime.status_message("El archivo no está guardado")		
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "{}")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0 
		elif myvar == 5:
				# Inserta 's'
				for region in self.view.sel():
					pos = region.end()
					self.view.insert(edit, pos, "0")

		elif myvar == -2:  
			self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
			myvar = 1

				
		update_status(self.view)
class BCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "b")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "7")

		elif myvar == 3:  
			view = self.view
			sel = view.sel()[0]
			row, col = view.rowcol(sel.begin())

			# Obtener línea y su indentación
			line_text = view.substr(view.line(sel))
			indent = len(line_text) - len(line_text.lstrip())

			# Si no hay indentación no hacemos nada
			if indent == 0:
				sublime.status_message("No hay indentación en esta línea.")
				return
			print(indent)
			self.view.run_command("fold_by_level", {"level": indent})
			myvar = 1
		elif myvar == 1:  
			self.view.run_command("fold")
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "_")
				myvar = 0 
				
		update_status(self.view)
class MCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "m")
		elif myvar == 5:
				# Inserta 's'
				for region in self.view.sel():
					pos = region.end()
					self.view.insert(edit, pos, "9")

		elif myvar == 3:  
			self.view.run_command("unfold_all")
			myvar = 1
		elif myvar == 1:  
			self.view.run_command("unfold")
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "_")
				myvar = 0 
				
		update_status(self.view)

class PCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "p")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "4")

		elif myvar == 2:  
		
			self.view.run_command("move", {"by": "lines", "forward": False, "extend": True})
		elif myvar == 1:  
			self.view.run_command("move", {"by": "lines", "forward": False})
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "[]")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0 
				
		update_status(self.view)

class TabCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
		   myvar = 4 
		elif myvar == 5:  
			myvar = 0
		elif myvar == 2:  
		
			self.view.run_command("unindent")
		update_status(self.view) 

class UCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "u")
		elif myvar == 5:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "6")

		elif myvar == 1:
			self.view.run_command("copy")
		
		elif myvar == 2:
			self.view.run_command("copy")
			self.view.run_command("move", {"by": "characters", "forward": True})
			self.view.run_command("move", {"by": "lines", "forward": False})
			myvar = 1
		elif myvar == -2:
			self.view.run_command("move", {"by": "characters", "forward": True})
			self.view.run_command("copy")
			myvar = 1

			
		update_status(self.view)
class WCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "w")
		elif myvar == 4:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, ",")
			myvar = 0

		elif myvar == 2:
			self.view.run_command("paste")
			self.view.run_command("move", {"by": "characters", "forward": True})
			self.view.run_command("move", {"by": "lines", "forward": False})
		elif myvar == 3:
			self.view.run_command("move_to", {"to": "haridbol"})
			myvar = 1
		elif myvar == -2:
			self.view.run_command("move", {"by": "characters", "forward": True})
			self.view.run_command("copy")
			myvar = 1
			self.view.window().run_command("set_bufer_master")
		elif myvar == 1:
			self.view.run_command("paste")
		update_status(self.view)
class FCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "f")
		elif myvar == 2:
			self.view.run_command("copy")
			self.view.run_command("move", {"by": "characters", "forward": True})
			myvar = 1
			self.view.window().run_command("set_bufer_master")
			self.view.window().run_command("show_panel", {"panel": "console", "toggle": True})
		elif myvar == 4:
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, ";")

			myvar = 0
			
		update_status(self.view)


class BackCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global buscar_view
		global buscar_mode
		if myvar == 0 and buscar_mode == 1:
			view = self.view

			for region in view.sel():
				pos = region.begin()

				# Nada que borrar si estás al inicio del archivo
				if pos == 0:
					continue

				# Borrar el carácter a la izquierda
				erase_region = sublime.Region(pos - 1, pos)
				view.erase(edit, erase_region)
		elif myvar == 1:
			view = self.view
			for region in view.sel():
				line = view.line(region)
				indent_str = view.substr(line).split(view.substr(line).lstrip())[0]

				# Insert new line below with same indent
				insertion_point = line.end()
				new_text = "\n" + indent_str

				view.insert(edit, insertion_point, new_text)

				# Move cursor to the new line
				new_pos = insertion_point + 1 + len(indent_str)
				view.sel().clear()
				view.sel().add(sublime.Region(new_pos, new_pos))
		elif myvar == 2:  
			self.view.run_command("left_delete")
			myvar = 1
		elif myvar == 5:  
			self.view.run_command("left_delete")
		if myvar == 0 and buscar_mode== 2:
			buscar_view.run_command("left_delete")
			
		update_status(self.view)

class ECommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "e")
		elif myvar == 2:  
			self.view.run_command("move", {"by": "characters", "forward": True, "extend": True})
		elif myvar == 3 :
			self.view.window().run_command("run_git_tool")
		
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "#")
				myvar = 0 
				
		
		update_status(self.view)

class XCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "x")
		elif myvar == 1:  
			self.view.run_command("unexpand_tabs")
		elif myvar == 3 :
			self.view.window().run_command("run_git_tool")
		
		elif myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "()")
				self.view.run_command("move", {"by": "characters", "forward": False, "extend": False})
				myvar = 0 
		
		update_status(self.view)

class ICommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		if myvar == 0 :
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "i")
		if myvar == 1:  
			self.view.window().run_command("next_view")
		if myvar == 3:  
			self.view.window().run_command("close_file")

		if myvar == 4:  
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, "/")
				myvar = 0 
		
		update_status(self.view)

class SpaceCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		global myvar
		global buscar_mode		
		if myvar == 0 and buscar_mode  == 1:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, " ")
		elif myvar == 5 and buscar_mode  == 1:
			# Inserta 's'
			for region in self.view.sel():
				pos = region.end()
				self.view.insert(edit, pos, " ")

		elif myvar == 4:
			myvar = 5
		elif myvar == -2:
		
			self.view.run_command("move", {"by": "characters", "forward": True})
			myvar = 0

		elif myvar == 1:
			myvar = 2
			window = sublime.active_window()
			view = window.active_view() if window else None
		elif myvar == 2:
			self.view.run_command("indent")
			
		if buscar_mode == 2:
			self.view.window().run_command("find_prev")
		update_status(self.view)

class KeepMyvarStatusListener(sublime_plugin.EventListener):
	"""Actualiza la barra de estado al cambiar de archivo o ventana."""
	def on_activated(self, view):
		update_status(view)

# CONFIGURACIÓN
BASE = "/home/octopus/Documents/sql"
SQL_USER = "SA"
SQL_PASS = "TuContraseña123!"
SQL_HOST = "localhost,1433"


# ------------------------------
#  ESCRIBIR UN ARCHIVO
# ------------------------------
def write_file(path, text):
	try:
		with open(path, "w") as f:
			f.write(text)
	except Exception as e:
		sublime.error_message(f"Error escribiendo {path}: {e}")


# ------------------------------
#  COMBINAR ARCHIVOS (MASTER)
# ------------------------------
def prepare_master():
	file_two = os.path.join(BASE, "bufer_two.sql")
	file_tres = os.path.join(BASE, "bufer_tres.sql")
	file_master = os.path.join(BASE, "bufer.sql")

	# Sobrescribir master con two
	subprocess.call(["cp", file_two, file_master])

	# Concatenar tres
	cmd = f"cat '{file_tres}' >> '{file_master}'"
	subprocess.call(["bash", "-c", cmd])


# ------------------------------
#  EJECUTAR SQLCMD
# ------------------------------

def run_sql():
	cmd = (
		f"cd {BASE} && /opt/mssql-tools/bin/sqlcmd -S {SQL_HOST} -U {SQL_USER} "
		f"-P '{SQL_PASS}' -C -i bufer.sql"
	)

	# Ejecutar y capturar output
	process = subprocess.Popen(
		cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
	)

	stdout, stderr = process.communicate()

	# Decodificar salida
	out = stdout.decode("utf-8", errors="ignore")
	err = stderr.decode("utf-8", errors="ignore")

	print("====== SQLCMD OUTPUT ======")
	print(out if out.strip() else "(Sin salida)")

	if err.strip():
		print("====== SQLCMD ERROR ======")
		print(err)

# ------------------------------
#  EJECUTAR main.py (pyqt)
# ------------------------------
def run_pyqt():
	
	HOST = '127.0.0.1' 
	PORT = 3000 
	ADDR = (HOST, PORT)
	client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	client.connect(ADDR)
	message =  'manuel'
	client.send(str.encode(message))
	client.close() 
# ------------------------------
#  COMMANDS PARA SUBLIME
# ------------------------------

class SetBuferTresCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		clipboard = sublime.get_clipboard()
		write_file(os.path.join(BASE, "bufer_tres.sql"), clipboard)


class SetBuferTwoCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		clipboard = sublime.get_clipboard()
		write_file(os.path.join(BASE, "bufer_two.sql"), clipboard)

class SetBuferMasterCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		clipboard = sublime.get_clipboard()
		write_file(os.path.join(BASE, "bufer_tres.sql"), clipboard)
		prepare_master()
		run_sql()


class SetBuferMasterPyqtCommand(sublime_plugin.TextCommand):
	def run(self, edit):
		clipboard = sublime.get_clipboard()
		write_file(os.path.join(BASE, "bufer_tres.sql"), clipboard)
		prepare_master()
		run_pyqt()
