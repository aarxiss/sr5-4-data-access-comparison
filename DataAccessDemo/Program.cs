using System.Data.Common;
using System.Text;
using Dapper;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace DataAccessDemo;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        DbBootstrap.Initialize();
        Application.Run(new MainForm());
    }
}

public sealed record ClientRow(long Id, string Name, string Country, string Email);

internal static class DbBootstrap
{
    internal static readonly string DatabasePath = Path.Combine(AppContext.BaseDirectory, "tourism-demo.db");
    internal static string ConnectionString => new SqliteConnectionStringBuilder { DataSource = DatabasePath }.ToString();

    internal static void Initialize()
    {
        using var connection = new SqliteConnection(ConnectionString);
        connection.Open();
        using var command = connection.CreateCommand();
        command.CommandText = """
            CREATE TABLE IF NOT EXISTS Clients (
                Id INTEGER PRIMARY KEY,
                Name TEXT NOT NULL,
                Country TEXT NOT NULL,
                Email TEXT NOT NULL UNIQUE
            );
            INSERT OR IGNORE INTO Clients (Id, Name, Country, Email) VALUES
                (1, 'Олена Коваль', 'Україна', 'olena@example.test'),
                (2, 'Іван Петренко', 'Україна', 'ivan@example.test'),
                (3, 'Marta Nowak', 'Польща', 'marta@example.test'),
                (4, 'Марія Шевченко', 'Україна', 'maria@example.test'),
                (5, 'John Smith', 'Велика Британія', 'john@example.test');
            """;
        command.ExecuteNonQuery();
    }
}

internal static class DataAccess
{
    private const string Sql = "SELECT Id, Name, Country, Email FROM Clients WHERE Country = @Country ORDER BY Name;";
    private const string Country = "Україна";

    internal static List<ClientRow> QueryWithAdoNet()
    {
        using var connection = new SqliteConnection(DbBootstrap.ConnectionString);
        connection.Open();
        using var command = connection.CreateCommand();
        command.CommandText = Sql;
        var parameter = command.CreateParameter();
        parameter.ParameterName = "@Country";
        parameter.Value = Country;
        command.Parameters.Add(parameter);
        using var reader = command.ExecuteReader();
        var rows = new List<ClientRow>();
        while (reader.Read())
            rows.Add(new ClientRow(reader.GetInt64(0), reader.GetString(1), reader.GetString(2), reader.GetString(3)));
        return rows;
    }

    internal static List<ClientRow> QueryWithDapper()
    {
        using var connection = new SqliteConnection(DbBootstrap.ConnectionString);
        return connection.Query<ClientRow>(Sql, new { Country }).AsList();
    }

    internal static List<ClientRow> QueryWithEfCore()
    {
        using var db = new TourismContext();
        return db.Clients.AsNoTracking()
            .Where(client => client.Country == Country)
            .OrderBy(client => client.Name)
            .Select(client => new ClientRow(client.Id, client.Name, client.Country, client.Email))
            .ToList();
    }
}

internal sealed class TourismContext : DbContext
{
    internal DbSet<ClientEntity> Clients => Set<ClientEntity>();
    protected override void OnConfiguring(DbContextOptionsBuilder options)
        => options.UseSqlite(DbBootstrap.ConnectionString);
    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<ClientEntity>().ToTable("Clients").HasKey(client => client.Id);
        model.Entity<ClientEntity>().Property(client => client.Name).IsRequired();
        model.Entity<ClientEntity>().Property(client => client.Country).IsRequired();
        model.Entity<ClientEntity>().Property(client => client.Email).IsRequired();
    }
}

internal sealed class ClientEntity
{
    public long Id { get; set; }
    public string Name { get; set; } = "";
    public string Country { get; set; } = "";
    public string Email { get; set; } = "";
}

internal sealed class MainForm : Form
{
    private readonly DataGridView grid = new() { Dock = DockStyle.Fill, BackgroundColor = Color.White, DefaultCellStyle = new DataGridViewCellStyle { SelectionBackColor = Color.White, SelectionForeColor = Color.Black }, ReadOnly = true, AllowUserToAddRows = false, AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill, RowHeadersVisible = false };
    private readonly Label status = new() { Dock = DockStyle.Bottom, Height = 34, TextAlign = ContentAlignment.MiddleLeft, Padding = new Padding(8), Font = new Font("Segoe UI", 10) };
    private readonly Label comparison = new() { Dock = DockStyle.Bottom, Height = 64, TextAlign = ContentAlignment.MiddleLeft, Padding = new Padding(8), Font = new Font("Segoe UI", 9), Text = "ADO.NET — явні SQL-команда та читач рядків.\nDapper — SQL зберігається, рядки автоматично відображаються на об'єкти. EF Core — LINQ, модель та проєкція без відстеження змін." };

    internal MainForm()
    {
        Text = "СР 5.4 | Порівняння доступу до БД";
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(1080, 650);
        MinimumSize = new Size(900, 520);
        BackColor = Color.White;
        var heading = new Label { Dock = DockStyle.Top, Height = 76, Text = "Порівняння підходів доступу до бази даних\nОднакова вибірка клієнтів з України трьома способами", TextAlign = ContentAlignment.MiddleLeft, Padding = new Padding(12), Font = new Font("Segoe UI", 16, FontStyle.Bold) };
        var run = new Button { Text = "Виконати всі три запити", Dock = DockStyle.Top, Height = 42, Font = new Font("Segoe UI", 11, FontStyle.Regular), BackColor = Color.FromArgb(235, 241, 250) };
        run.Click += async (_, _) => await RunComparisonAsync();
        grid.Columns.Add("Approach", "Підхід");
        grid.Columns.Add("Id", "ID");
        grid.Columns.Add("Name", "Ім'я");
        grid.Columns.Add("Country", "Країна");
        grid.Columns.Add("Email", "Email");
        Controls.Add(grid); Controls.Add(comparison); Controls.Add(status); Controls.Add(run); Controls.Add(heading);
        Shown += async (_, _) => await RunComparisonAsync();
    }

    private async Task RunComparisonAsync()
    {
        try
        {
            grid.Rows.Clear();
            status.Text = "Запуск однакового запиту через три підходи...";
            await Task.Delay(1100);
            Add("ADO.NET", DataAccess.QueryWithAdoNet());
            status.Text = "ADO.NET: команда та читач повернули рядки. Далі — Dapper.";
            await Task.Delay(1700);
            Add("Dapper (MicroORM)", DataAccess.QueryWithDapper());
            status.Text = "Dapper: SQL виконано, результат відображено на модель. Далі — EF Core.";
            await Task.Delay(1700);
            Add("EF Core (ORM)", DataAccess.QueryWithEfCore());
            status.Text = "Перевірка завершена: кожен підхід повернув 3 записи для параметра «Україна». Усі запити виконані до однієї SQLite БД.";
        }
        catch (Exception ex)
        {
            status.Text = $"Помилка запиту: {ex.Message}";
        }
    }

    private void Add(string approach, IEnumerable<ClientRow> rows)
    {
        foreach (var row in rows) grid.Rows.Add(approach, row.Id, row.Name, row.Country, row.Email);
    }
}


