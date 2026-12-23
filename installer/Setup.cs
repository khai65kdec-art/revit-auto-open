// Revit Auto Open - one-file installer. Author: Nguyen Sy Khai
// Double-click: installs or updates the pyRevit extension for the current user, no admin rights.
// It writes only the app's own files: a renamed tab, other panels and extra buttons stay,
// and schedules (in %APPDATA%\RevitAutoOpen-pyRevit) are not touched.
// "/silent" installs without a window (exit code 0 = OK).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Runtime.Versioning;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;

[assembly: AssemblyTitle("Revit Auto Open installer")]
[assembly: AssemblyProduct("Revit Auto Open")]
[assembly: AssemblyCompany("Nguyen Sy Khai")]
[assembly: AssemblyCopyright("MIT License, 2026 Nguyen Sy Khai")]
[assembly: TargetFramework(".NETFramework,Version=v4.5")]

namespace RevitAutoOpenSetup
{
    class Result
    {
        public bool Ok;
        public string Title;
        public string Text;
        public Result(bool ok, string title, string text) { Ok = ok; Title = title; Text = text; }
    }

    static class Installer
    {
        const string PanelInZip = "Auto Open.tab/Auto Open.panel/";
        static readonly Encoding Utf8 = new UTF8Encoding(false);

        static string AppData { get { return Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData); } }

        public static Result Run()
        {
            try
            {
                string pyrevit = Path.Combine(AppData, "pyRevit");
                if (!Directory.Exists(pyrevit))
                    return new Result(false, "pyRevit was not found",
                        "Revit Auto Open runs inside pyRevit. Install pyRevit, start Revit once, then open this file again.\n\nNothing was installed.");

                Dictionary<string, byte[]> files = Payload();
                string version = VersionOf(Utf8.GetString(files["lib/autoopen/__init__.py"]));
                List<string> targets = FindInstalled(pyrevit);
                bool fresh = targets.Count == 0;
                if (fresh) targets.Add(Path.Combine(pyrevit, "Extensions", "RevitAutoOpen.extension"));

                string before = fresh ? null : targets.Select(InstalledVersion).OrderBy(v => Parse(v)).Last();
                if (!fresh && Parse(before) > Parse(version))
                    return new Result(false, "A newer version is already installed",
                        "Version " + before + " is on this PC. This file is version " + version + ", so nothing was changed. You can delete this file.");

                for (int i = 0; i < targets.Count; i++)
                    Install(files, targets[i], i);

                string title = fresh ? "Version " + version + " is installed"
                    : before == version ? "Version " + version + " is installed again"
                    : "Updated to version " + version;
                string next = Process.GetProcessesByName("Revit").Length > 0
                    ? "In the open Revit: pyRevit tab > Reload."
                    : "Start Revit.";
                string text = next + "\nThe buttons are in the \"Auto Open\" panel.\n\n" +
                    (fresh ? "First time: click PC Check." : (before == version ? "" : "Before: version " + before + ". ") + "Your schedules are kept.");
                return new Result(true, title, text);
            }
            catch (Exception ex)
            {
                return new Result(false, "Could not install", ex.Message);
            }
        }

        static Dictionary<string, byte[]> Payload()
        {
            var files = new Dictionary<string, byte[]>();
            using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
            using (var zip = new ZipArchive(s))
                foreach (ZipArchiveEntry e in zip.Entries)
                {
                    if (e.FullName.EndsWith("/")) continue;
                    using (Stream r = e.Open())
                    using (var m = new MemoryStream()) { r.CopyTo(m); files[e.FullName] = m.ToArray(); }
                }
            return files;
        }

        /// <summary>Extension folders that hold this app: pyRevit's own folder and the custom folders in its settings.</summary>
        static List<string> FindInstalled(string pyrevit)
        {
            var roots = new List<string> { Path.Combine(pyrevit, "Extensions") };
            string ini = Path.Combine(pyrevit, "pyRevit_config.ini");
            if (File.Exists(ini))
            {
                Match line = Regex.Match(File.ReadAllText(ini), @"^\s*userextensions\s*=\s*(.*)$", RegexOptions.Multiline);
                foreach (Match m in Regex.Matches(line.Groups[1].Value, "\"((?:[^\"\\\\]|\\\\.)*)\""))
                    roots.Add(Unescape(m.Groups[1].Value));
            }
            var found = new List<string>();
            foreach (string root in roots)
            {
                try
                {
                    if (!Directory.Exists(root)) continue;
                    foreach (string d in new[] { root }.Concat(Directory.GetDirectories(root, "*.extension")))
                    {
                        string full = Path.GetFullPath(d).TrimEnd('\\', '/');
                        if (File.Exists(InitFile(full)) && !found.Contains(full, StringComparer.OrdinalIgnoreCase)) found.Add(full);
                    }
                }
                catch (Exception) { } // a folder that cannot be read is not our install
            }
            return found;
        }

        /// <summary>"D:\\\\Tools" -> "D:\Tools" (also when escaped twice); "\\server" keeps its two backslashes.</summary>
        static string Unescape(string path)
        {
            string p = Regex.Replace(path, @"\\+", @"\");
            return p.StartsWith(@"\") ? @"\" + p : p;
        }

        static string InitFile(string ext) { return Path.Combine(ext, "lib", "autoopen", "__init__.py"); }

        static string InstalledVersion(string ext) { return VersionOf(File.ReadAllText(InitFile(ext))); }

        static string VersionOf(string init)
        {
            Match m = Regex.Match(init, "^VERSION = \"([0-9.]+)\"", RegexOptions.Multiline);
            return m.Success ? m.Groups[1].Value : "0.0";
        }

        static Version Parse(string v)
        {
            int[] p = v.Split('.').Select(int.Parse).Concat(new[] { 0, 0, 0 }).Take(3).ToArray();
            return new Version(p[0], p[1], p[2]);
        }

        static string FindPanel(string ext)
        {
            if (Directory.Exists(ext))
                foreach (string tab in Directory.GetDirectories(ext, "*.tab"))
                    if (Directory.Exists(Path.Combine(tab, "Auto Open.panel"))) return Path.Combine(tab, "Auto Open.panel");
            return Path.Combine(ext, "Auto Open.tab", "Auto Open.panel");
        }

        static List<KeyValuePair<string, byte[]>> Plan(Dictionary<string, byte[]> files, string ext)
        {
            string panel = FindPanel(ext);
            var plan = new List<KeyValuePair<string, byte[]>>();
            foreach (var f in files)
            {
                string target;
                byte[] data = f.Value;
                if (f.Key.StartsWith(PanelInZip))
                {
                    string sub = f.Key.Substring(PanelInZip.Length);
                    target = Path.Combine(panel, Local(sub));
                    if (sub == "bundle.yaml" && File.Exists(target))
                        data = Utf8.GetBytes(MergeLayout(Utf8.GetString(data), File.ReadAllText(target), panel));
                }
                else if (f.Key.Contains(".tab/"))
                {
                    target = Path.Combine(Path.GetDirectoryName(panel), Local(f.Key.Substring(f.Key.IndexOf('/') + 1)));
                    if (File.Exists(target)) continue; // keep the tab's own name and order
                }
                else target = Path.Combine(ext, Local(f.Key));
                plan.Add(new KeyValuePair<string, byte[]>(target, data));
            }
            return plan;
        }

        static string Local(string zipPath) { return zipPath.Replace('/', Path.DirectorySeparatorChar); }

        static List<string> Layout(string yaml)
        {
            return Regex.Matches(yaml, @"^\s*-\s*(\S.*?)\s*$", RegexOptions.Multiline).Cast<Match>().Select(m => m.Groups[1].Value).ToList();
        }

        /// <summary>New button order + the buttons this PC has on top of it.</summary>
        static string MergeLayout(string fresh, string old, string panel)
        {
            List<string> have = Layout(fresh);
            List<string> extra = Layout(old).Where(b => !have.Contains(b) &&
                new[] { ".pushbutton", ".pulldown", ".stack" }.Any(k => Directory.Exists(Path.Combine(panel, b + k)))).ToList();
            return extra.Count == 0 ? fresh : fresh.TrimEnd() + "\r\n" + string.Concat(extra.Select(b => "  - " + b + "\r\n"));
        }

        /// <summary>Backs up the files it replaces, then writes. Puts everything back on an error.</summary>
        static void Install(Dictionary<string, byte[]> files, string ext, int index)
        {
            var plan = Plan(files, ext);
            var old = new Dictionary<string, byte[]>();
            var done = new List<string>();
            string backup = null;
            try
            {
                if (File.Exists(InitFile(ext)))
                    backup = Path.Combine(AppData, "RevitAutoOpen-pyRevit", "backup",
                        "v" + InstalledVersion(ext) + (index > 0 ? "-" + (index + 1) : ""));
                foreach (var f in plan)
                {
                    if (!File.Exists(f.Key)) continue;
                    old[f.Key] = File.ReadAllBytes(f.Key);
                    if (backup == null) continue;
                    string copy = Path.Combine(backup, f.Key.Substring(ext.Length + 1));
                    Directory.CreateDirectory(Path.GetDirectoryName(copy));
                    File.WriteAllBytes(copy, old[f.Key]);
                }
                foreach (var f in plan)
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(f.Key));
                    done.Add(f.Key);
                    File.WriteAllBytes(f.Key, f.Value);
                }
            }
            catch (Exception ex)
            {
                bool failed = false;
                foreach (string f in done)
                {
                    try
                    {
                        if (old.ContainsKey(f)) File.WriteAllBytes(f, old[f]);
                        else if (File.Exists(f)) File.Delete(f);
                    }
                    catch (Exception) { failed = true; }
                }
                throw new Exception(ex.Message + "\n\n" + (failed && backup != null
                    ? "Some old files could not be put back. They are in:\n" + backup
                    : "Nothing was changed."));
            }
        }
    }

    class SetupWindow : Form
    {
        readonly Label title = new Label();
        readonly Label text = new Label();
        readonly Button close = new Button();

        public SetupWindow()
        {
            SuspendLayout();
            AutoScaleDimensions = new SizeF(96, 96);
            AutoScaleMode = AutoScaleMode.Dpi;
            Text = "Revit Auto Open";
            Font = new Font("Segoe UI", 9.75f);
            BackColor = Color.White;
            ForeColor = Color.FromArgb(59, 68, 83);
            ClientSize = new Size(460, 230);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = MinimizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);

            title.SetBounds(24, 22, 412, 32);
            title.Font = new Font("Segoe UI Semibold", 14f);
            title.Text = "Installing...";
            text.SetBounds(26, 64, 410, 116);
            close.SetBounds(336, 186, 100, 30);
            close.Text = "Close";
            close.FlatStyle = FlatStyle.System;
            close.Click += delegate { Close(); };
            AcceptButton = CancelButton = close;
            Controls.AddRange(new Control[] { title, text, close });
            ResumeLayout(false);
            Shown += delegate
            {
                Refresh();
                Result r = Installer.Run();
                title.Text = r.Title;
                if (!r.Ok) title.ForeColor = Color.FromArgb(178, 34, 34);
                text.Text = r.Text;
            };
        }
    }

    static class Program
    {
        [STAThread]
        static int Main(string[] args)
        {
            if (args.Any(a => a.Equals("/silent", StringComparison.OrdinalIgnoreCase)))
            {
                Result r = Installer.Run();
                Console.WriteLine(r.Title + "\n" + r.Text);
                return r.Ok ? 0 : 1;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupWindow());
            return 0;
        }
    }
}
