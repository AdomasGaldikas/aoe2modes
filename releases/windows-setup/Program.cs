using System;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("CBA RAM and RA Speed Setup")]
[assembly: AssemblyProduct("CBA Hero 4v4")]
[assembly: AssemblyDescription("Installs RAM v0.13.0 and RA Speed v0.2.0 for Age of Empires II: Definitive Edition")]
[assembly: AssemblyVersion("0.13.0.0")]
[assembly: AssemblyFileVersion("0.13.0.0")]

namespace CbaSetup
{
    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            AppContext.SetSwitch("Switch.System.IO.UseLegacyPathHandling", false);
            AppContext.SetSwitch("Switch.System.IO.BlockLongPaths", false);
            if (args.Length == 0)
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Application.Run(new SetupWindow());
                return 0;
            }
            if (args.Length < 2 || args.Length > 3 || args[0] != "--profile" ||
                (args.Length == 3 && args[2] != "--ram-only" && args[2] != "--speed-only"))
            {
                Console.Error.WriteLine("Usage: Setup.exe --profile <numbered profile folder> [--ram-only | --speed-only]");
                return 2;
            }
            try
            {
                bool ram = args.Length == 2 || args[2] == "--ram-only";
                bool speed = args.Length == 2 || args[2] == "--speed-only";
                Installer.Install(args[1], ram, speed, Console.WriteLine);
                return 0;
            }
            catch (Exception error)
            {
                Console.Error.WriteLine(error.Message);
                return 1;
            }
        }
    }
}
