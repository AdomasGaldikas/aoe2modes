using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace CbaSetup
{
    public sealed class SetupWindow : Form
    {
        private readonly ComboBox profiles = new ComboBox();
        private readonly Button browse = new Button();
        private readonly CheckBox ram = new CheckBox();
        private readonly CheckBox speed = new CheckBox();
        private readonly TextBox output = new TextBox();
        private readonly Button install = new Button();
        private readonly Button close = new Button();
        private bool installing;

        public SetupWindow()
        {
            Text = "CBA private beta for Age of Empires II: Definitive Edition";
            Font = SystemFonts.MessageBoxFont;
            AutoScaleMode = AutoScaleMode.Font;
            StartPosition = FormStartPosition.CenterScreen;
            MinimumSize = new Size(500, 410);
            ClientSize = new Size(645, 455);

            var layout = new TableLayoutPanel {
                Dock = DockStyle.Fill, Padding = new Padding(16), ColumnCount = 1, RowCount = 7
            };
            layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
            for (int row = 0; row < layout.RowCount; row++)
                layout.RowStyles.Add(new RowStyle(row == 5 ? SizeType.Percent : SizeType.AutoSize, 100));
            Controls.Add(layout);

            var explanation = Caption("Close AoE II: DE before installing the private beta. Older builds stay installed.");
            layout.Controls.Add(explanation, 0, 0);
            ram.Text = "CBA Hero 4v4 RAM v0.14.5 (local Data Mod)";
            speed.Text = "CBA Hero 4v4 RA Speed v0.3.5";
            var modes = new FlowLayoutPanel {
                AutoSize = true, Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown,
                WrapContents = false, Margin = new Padding(0, 4, 0, 8)
            };
            foreach (var mode in new[] { ram, speed })
            {
                mode.AutoSize = true;
                mode.Checked = true;
                mode.CheckedChanged += delegate { UpdateInstallButton(); };
                modes.Controls.Add(mode);
            }
            layout.Controls.Add(modes, 0, 1);
            layout.Controls.Add(Caption("Game profile folder"), 0, 2);

            var picker = new TableLayoutPanel { AutoSize = true, Dock = DockStyle.Fill, ColumnCount = 2 };
            picker.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
            picker.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            profiles.AccessibleName = "Game profile folder";
            profiles.DropDownStyle = ComboBoxStyle.DropDownList;
            profiles.Anchor = AnchorStyles.Left | AnchorStyles.Right;
            profiles.SelectedIndexChanged += delegate {
                ShowSelection();
            };
            picker.Controls.Add(profiles, 0, 0);
            browse.Text = "&Browse...";
            browse.AutoSize = true;
            browse.Click += delegate { BrowseProfile(); };
            picker.Controls.Add(browse, 1, 0);
            layout.Controls.Add(picker, 0, 3);
            layout.Controls.Add(Caption("Installation details"), 0, 4);
            output.AccessibleName = "Installation details";
            output.Multiline = true;
            output.ReadOnly = true;
            output.ScrollBars = ScrollBars.Vertical;
            output.Dock = DockStyle.Fill;
            layout.Controls.Add(output, 0, 5);
            var actions = new FlowLayoutPanel {
                AutoSize = true, Dock = DockStyle.Fill, FlowDirection = FlowDirection.RightToLeft
            };
            close.Text = "&Close";
            close.AutoSize = true;
            close.Click += delegate { Close(); };
            install.Text = "&Install";
            install.AutoSize = true;
            install.Click += delegate { StartInstall(); };
            actions.Controls.Add(close);
            actions.Controls.Add(install);
            layout.Controls.Add(actions, 0, 6);
            AcceptButton = install;
            CancelButton = close;

            string[] found = DiscoverProfiles();
            profiles.Items.AddRange(found);
            if (found.Length == 1)
                profiles.SelectedIndex = 0;
            else
                ShowSelection();
        }

        private static Label Caption(string text)
        {
            return new Label { Text = text, AutoSize = true, Margin = new Padding(3, 5, 3, 2) };
        }

        private static string GameProfilesRoot()
        {
            string home = Environment.GetEnvironmentVariable("USERPROFILE");
            if (String.IsNullOrWhiteSpace(home))
                home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            return Path.Combine(home, "Games", "Age of Empires 2 DE");
        }

        internal static string[] DiscoverProfiles()
        {
            var found = new List<string>();
            string zero = null;
            try
            {
                foreach (string path in Directory.GetDirectories(GameProfilesRoot()))
                {
                    if (!Installer.IsProfile(path)) continue;
                    if (Path.GetFileName(path) == "0") zero = path;
                    else found.Add(path);
                }
            }
            catch (IOException) { }
            catch (UnauthorizedAccessException) { }
            if (found.Count == 0 && zero != null) found.Add(zero);
            found.Sort(StringComparer.OrdinalIgnoreCase);
            return found.ToArray();
        }

        private void BrowseProfile()
        {
            using (var dialog = new FolderBrowserDialog())
            {
                dialog.Description = "Select your numbered AoE II: DE game profile folder.";
                dialog.ShowNewFolderButton = false;
                if (profiles.SelectedItem != null) dialog.SelectedPath = (string)profiles.SelectedItem;
                else if (Directory.Exists(GameProfilesRoot())) dialog.SelectedPath = GameProfilesRoot();
                if (dialog.ShowDialog(this) != DialogResult.OK) return;
                string selected = dialog.SelectedPath;
                if (!Installer.IsProfile(selected))
                {
                    MessageBox.Show(this, "Choose the numbered folder that the game created for your account. Launch AoE II: DE once if you have not played on this PC yet.",
                        "Choose a game profile", MessageBoxButtons.OK, MessageBoxIcon.Information);
                    return;
                }
                int index = profiles.FindStringExact(selected);
                if (index < 0) index = profiles.Items.Add(selected);
                profiles.SelectedIndex = index;
            }
        }

        private void ShowSelection()
        {
            if (profiles.SelectedItem != null)
                output.Text = "Ready to install in " + profiles.SelectedItem;
            else if (profiles.Items.Count == 0)
                output.Text = "No game profile was found. Launch Age of Empires II: Definitive Edition once, then browse to your numbered profile folder.";
            else
                output.Text = "This PC has several game profiles. Choose the numbered folder for the account you use to play.";
            UpdateInstallButton();
        }

        private void UpdateInstallButton()
        {
            install.Enabled = !installing && profiles.SelectedItem != null && (ram.Checked || speed.Checked);
        }

        private void SetInstalling(bool value)
        {
            installing = value;
            profiles.Enabled = browse.Enabled = ram.Enabled = speed.Enabled = close.Enabled = !value;
            UseWaitCursor = value;
            UpdateInstallButton();
        }

        private void StartInstall()
        {
            if (!install.Enabled) return;
            string profile = (string)profiles.SelectedItem;
            bool installRam = ram.Checked;
            bool installSpeed = speed.Checked;
            output.Text = "Installing in " + profile + Environment.NewLine;
            SetInstalling(true);

            var worker = new BackgroundWorker { WorkerReportsProgress = true };
            worker.DoWork += delegate {
                Installer.Install(profile, installRam, installSpeed,
                    delegate(string message) { worker.ReportProgress(0, message); });
            };
            worker.ProgressChanged += delegate(object sender, ProgressChangedEventArgs args) {
                output.AppendText((string)args.UserState + Environment.NewLine);
            };
            worker.RunWorkerCompleted += delegate(object sender, RunWorkerCompletedEventArgs args) {
                SetInstalling(false);
                worker.Dispose();
                if (args.Error != null)
                {
                    output.AppendText("Installation could not finish. " + args.Error.Message);
                    return;
                }
                output.AppendText(Environment.NewLine + "Installation complete. Start or restart AoE II: DE.");
                if (installRam)
                {
                    output.AppendText(Environment.NewLine + "For a private skirmish, choose the RAM v0.14.5 local Data Mod and the CBA Hero 4v4 RAM v0.14.5 scenario. Start a fresh match. Pick different civilizations for the fastest Castle waves.");
                }
                if (installSpeed)
                    output.AppendText(Environment.NewLine + "For RA Speed, choose the Definitive Set and the CBA Hero 4v4 RA Speed v0.3.5 custom scenario. Select your white King to check the team wave timer.");
                output.AppendText(Environment.NewLine + "Choose the default AI for computer players. Leave Full Tech Tree unchecked and start a fresh match.");
                close.Focus();
            };
            worker.RunWorkerAsync();
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            if (installing && e.CloseReason == CloseReason.UserClosing) e.Cancel = true;
            base.OnFormClosing(e);
        }
    }
}
