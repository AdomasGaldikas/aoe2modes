using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace CbaSetup
{
    public sealed class SetupWindow : Form
    {
        private const string RamListing = "https://www.ageofempires.com/mods/details/551448/";
        private readonly ComboBox profiles = new ComboBox();
        private readonly Button browse = new Button();
        private readonly CheckBox ram = new CheckBox();
        private readonly CheckBox speed = new CheckBox();
        private readonly TextBox output = new TextBox();
        private readonly LinkLabel subscription = new LinkLabel();
        private readonly Button install = new Button();
        private readonly Button close = new Button();
        private bool installing;

        public SetupWindow()
        {
            Text = "CBA for Age of Empires II: Definitive Edition";
            Font = SystemFonts.MessageBoxFont;
            AutoScaleMode = AutoScaleMode.Font;
            StartPosition = FormStartPosition.CenterScreen;
            MinimumSize = new Size(500, 410);
            ClientSize = new Size(645, 455);

            var layout = new TableLayoutPanel {
                Dock = DockStyle.Fill, Padding = new Padding(16), ColumnCount = 1, RowCount = 8
            };
            layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
            for (int row = 0; row < layout.RowCount; row++)
                layout.RowStyles.Add(new RowStyle(row == 5 ? SizeType.Percent : SizeType.AutoSize, 100));
            Controls.Add(layout);

            var explanation = Caption("Choose the modes to install for your AoE II: DE profile.");
            layout.Controls.Add(explanation, 0, 0);
            ram.Text = "CBA Hero 4v4 RAM v0.13.0";
            speed.Text = "CBA Hero 4v4 RA Speed v0.2.0";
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
                subscription.Visible = false;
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
            subscription.Text = "Open the published RAM Data Mod on Age Mods";
            subscription.AutoSize = true;
            subscription.Visible = false;
            subscription.LinkClicked += delegate {
                try { Process.Start(new ProcessStartInfo(RamListing) { UseShellExecute = true }); }
                catch (Win32Exception) { output.AppendText(Environment.NewLine + RamListing); }
            };
            layout.Controls.Add(subscription, 0, 6);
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
            layout.Controls.Add(actions, 0, 7);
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
            subscription.Visible = false;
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
                    output.AppendText(Environment.NewLine + "RAM multiplayer: subscribe using the link below. When hosting, select the published RAM v0.13.0 Data Mod and the CBA Hero 4v4 RAM v0.13.0 custom scenario.");
                    subscription.Visible = true;
                }
                if (installSpeed)
                    output.AppendText(Environment.NewLine + "RA Speed: choose the Definitive Set and the CBA Hero 4v4 RA Speed v0.2.0 custom scenario.");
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
