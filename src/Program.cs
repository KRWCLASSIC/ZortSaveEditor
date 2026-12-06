using System;
using System.IO;
using System.Runtime.InteropServices;
using TwoSharpFourQt;
using Zse.Services;
using Zse.UI;

namespace Zse;

public static partial class Program
{
    [LibraryImport("user32.dll", EntryPoint = "MessageBoxW", StringMarshalling = StringMarshalling.Utf16)]
    private static partial int MessageBoxW(IntPtr hWnd, string lpText, string lpCaption, uint uType);

    [STAThread]
    public static int Main(string[] args)
    {
        try
        {
            QApplication.UnhandledException += ex =>
            {
                File.WriteAllText("crash.log", ex.ToString());
                MessageBoxW(IntPtr.Zero, ex.Message + "\n\nSee crash.log for full details.", "Zort Save Editor Error", 0x10);
            };

            // 1. Initialize save manager & scan default directories
            var saveManager = new SaveManager();
            saveManager.LoadAll();

            // 2. Create Qt6 Application via TwoSharpFourQt
            using var app = new QApplication(args);
            app.SetTheme(saveManager.Config.IsDarkMode ? QTheme.Dark : QTheme.Light);

            // 3. Construct and display the UI
            using var window = new MainWindow(app, saveManager);
            window.Show();

            // 4. Enter Qt Event Loop
            return app.Run();
        }
        catch (Exception ex)
        {
            File.WriteAllText("crash.log", ex.ToString());
            MessageBoxW(IntPtr.Zero, ex.Message + "\n\nSee crash.log for full details.", "Zort Save Editor Fatal Error", 0x10);
            return 1;
        }
    }
}
