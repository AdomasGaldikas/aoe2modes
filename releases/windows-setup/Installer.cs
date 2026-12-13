using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Threading;

namespace CbaSetup
{
    internal static class Installer
    {
        internal const string RamScenario = "CBA Hero 4v4 RAM v0.14.1.aoe2scenario";
        internal const string SpeedScenario = "CBA Hero 4v4 RA Speed v0.3.1.aoe2scenario";
        internal const string RamZipHash = "a9a345754066b57b202ef13dc449b725502bcec1d2507af29a5e1d86a6edc6b8";
        internal const string SpeedHash = "d1b24e446e40cab26e931494576792e5ddba83d876d865b02ec3a5fd8fa06a5c";
        private const string RamModDir = @"mods\local\RAM-v0.14.1";
        // DE rewrites local RAM 0.14.1 info.json with Author "Unpublished" and CacheStatus 0.
        // Accept only that exact second version and leave it in place on upgrades.
        private const string CachedRamInfoHash = "ae8ad2423b7046cb650a27de2da58635f6fac978953a8d26f5b2866141f900f8";

        private static string ExtendedPath(string path)
        {
            string full = Path.GetFullPath(path).TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
            if (full.StartsWith(@"\\?\", StringComparison.Ordinal))
                return full;
            if (full.StartsWith(@"\\", StringComparison.Ordinal))
                return @"\\?\UNC\" + full.Substring(2);
            return @"\\?\" + full;
        }

        internal static bool IsProfile(string path)
        {
            if (String.IsNullOrWhiteSpace(path))
                return false;
            path = ExtendedPath(path);
            if (!Directory.Exists(path))
                return false;
            string name = new DirectoryInfo(path).Name;
            return name.Length > 0 && name.All(c => c >= '0' && c <= '9') &&
                (Directory.Exists(Path.Combine(path, "resources")) || Directory.Exists(Path.Combine(path, "mods"))
                 || Directory.Exists(Path.Combine(path, "profile")));
        }

        internal static void Install(string profile, bool ram, bool speed, Action<string> report)
        {
            if (!ram && !speed)
                throw new ArgumentException("Choose at least one mode.");
            if (!IsProfile(profile))
                throw new ArgumentException("Choose the numbered AoE II DE profile folder. If it is missing, launch the game once.");
            profile = ExtendedPath(profile);
            using (var mutex = new Mutex(false, @"Local\Wiorius.CbaPlaytestSetup"))
            {
                bool acquired;
                try { acquired = mutex.WaitOne(0); }
                catch (AbandonedMutexException) { acquired = true; }
                if (!acquired)
                    throw new IOException("Another CBA installer is running. Let it finish and try again.");
                try { InstallFiles(profile, ram, speed, report); }
                finally { mutex.ReleaseMutex(); }
            }
        }

        private static bool HashMatches(Stream stream, string expectedHash)
        {
            using (var sha = SHA256.Create())
            {
                var actual = BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "");
                return String.Equals(actual, expectedHash, StringComparison.OrdinalIgnoreCase);
            }
        }

        private static Stream OpenPayload(string name, string expectedHash)
        {
            Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream(name);
            if (stream == null)
                throw new InvalidDataException("An installer payload is missing. Download a fresh copy.");
            try
            {
                if (!HashMatches(stream, expectedHash))
                    throw new InvalidDataException("The installer payload failed its checksum. Download a fresh copy.");
                stream.Position = 0;
                return stream;
            }
            catch { stream.Dispose(); throw; }
        }

        private static void InstallFiles(string profile, bool ram, bool speed, Action<string> report)
        {
            var stage = Directory.CreateDirectory(Path.Combine(profile, ".cba-setup-" + Guid.NewGuid().ToString("N")));
            var files = new List<string>();
            var scenarioDir = Path.Combine("resources", "_common", "scenario");
            try
            {
                if (ram)
                {
                    report("Checking and unpacking RAM v0.14.1...");
                    using (var stream = OpenPayload("ram.zip", RamZipHash))
                    using (var archive = new ZipArchive(stream, ZipArchiveMode.Read))
                    {
                        foreach (var entry in archive.Entries)
                        {
                            if (entry.Name.Length == 0)
                                continue;
                            string relative = Path.Combine(RamModDir, entry.FullName.Replace('/', Path.DirectorySeparatorChar));
                            using (var content = entry.Open())
                                StageFile(stage.FullName, relative, content);
                            files.Add(relative);
                        }
                    }
                    var ramScenario = Path.Combine(scenarioDir, RamScenario);
                    using (var source = File.OpenRead(Path.Combine(stage.FullName, RamModDir, ramScenario)))
                        StageFile(stage.FullName, ramScenario, source);
                    files.Add(ramScenario);
                }
                if (speed)
                {
                    report("Checking RA Speed v0.3.1...");
                    var output = Path.Combine(scenarioDir, SpeedScenario);
                    using (var content = OpenPayload("speed.aoe2scenario", SpeedHash))
                        StageFile(stage.FullName, output, content);
                    files.Add(output);
                }
                report("Checking your profile for existing files...");
                var missing = new List<string>();
                foreach (string relative in files)
                {
                    string target = Path.Combine(profile, relative);
                    CheckTarget(profile, target);
                    if (!File.Exists(target))
                        missing.Add(relative);
                    else if (!FilesMatch(target, Path.Combine(stage.FullName, relative)) &&
                             !IsCachedRamInfo(relative, target))
                        throw new IOException("A different file already exists at " + target +
                            ". Move your copy somewhere safe and run setup again.");
                }
                if (missing.Count == 0)
                {
                    report("The selected modes are already installed.");
                    return;
                }
                report(missing.Count == 1 ? "Installing 1 new file..." : "Installing " + missing.Count + " new files...");
                Commit(profile, stage.FullName, missing);
            }
            finally { stage.Delete(true); }
        }

        private static void StageFile(string stage, string relative, Stream content)
        {
            string destination = Path.GetFullPath(Path.Combine(stage, relative));
            if (!destination.StartsWith(stage + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("An installer entry has an invalid path.");
            Directory.CreateDirectory(Path.GetDirectoryName(destination));
            using (var output = new FileStream(destination, FileMode.CreateNew, FileAccess.Write, FileShare.None))
                content.CopyTo(output);
        }

        private static void CheckTarget(string profile, string target)
        {
            for (string path = target; !String.Equals(path, profile, StringComparison.OrdinalIgnoreCase);
                 path = Path.GetDirectoryName(path))
            {
                FileAttributes flags;
                try { flags = File.GetAttributes(path); }
                catch (FileNotFoundException) { continue; }
                catch (DirectoryNotFoundException) { continue; }
                if ((flags & FileAttributes.ReparsePoint) != 0)
                    throw new IOException("Setup found a linked file or folder at " + path + ". Choose a regular profile folder.");
                bool isDirectory = (flags & FileAttributes.Directory) != 0;
                bool shouldBeDirectory = !String.Equals(path, target, StringComparison.OrdinalIgnoreCase);
                if (isDirectory != shouldBeDirectory)
                    throw new IOException("An existing file or folder is in the way at " + path + ".");
            }
        }

        private static bool IsCachedRamInfo(string relative, string target)
        {
            if (relative != RamModDir + @"\info.json")
                return false;
            using (var stream = File.OpenRead(target))
                return HashMatches(stream, CachedRamInfoHash);
        }

        private static bool FilesMatch(string left, string right)
        {
            if (new FileInfo(left).Length != new FileInfo(right).Length)
                return false;
            using (var sha = SHA256.Create())
            using (var first = File.OpenRead(left))
            using (var second = File.OpenRead(right))
                return sha.ComputeHash(first).SequenceEqual(sha.ComputeHash(second));
        }

        private static void Commit(string profile, string stage, List<string> missing)
        {
            var installed = new List<string>();
            try
            {
                foreach (string relative in missing)
                {
                    var target = Path.Combine(profile, relative);
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    File.Move(Path.Combine(stage, relative), target);
                    installed.Add(target);
                }
            }
            catch
            {
                // Only files successfully created by this run can be rolled back.
                foreach (string path in installed)
                    File.Delete(path);
                throw;
            }
        }
    }
}
