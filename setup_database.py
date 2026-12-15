from pathlib import Path

root = Path(__file__).parent

# Create database context directory
data_dir = root / "src/LinkSupply.Infrastructure/Data"
data_dir.mkdir(parents=True, exist_ok=True)

# Create LinkSupplyDbContext.cs
context_file = data_dir / "LinkSupplyDbContext.cs"

context_file.write_text("""using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Infrastructure.Data;

public class LinkSupplyDbContext : DbContext
{
    public LinkSupplyDbContext(DbContextOptions<LinkSupplyDbContext> options)
        : base(options)
    {
    }
}
""")

# Configure Program.cs
program_file = root / "src/LinkSupply.Web/Program.cs"

program_file.write_text("""using LinkSupply.Infrastructure.Data;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// Register MVC
builder.Services.AddControllersWithViews();

// Configure SQL Server
var connectionString = builder.Configuration
    .GetConnectionString("DefaultConnection");

if (string.IsNullOrWhiteSpace(connectionString))
{
    throw new InvalidOperationException(
        "Database connection string 'DefaultConnection' is missing.");
}

builder.Services.AddDbContext<LinkSupplyDbContext>(options =>
    options.UseSqlServer(connectionString));

var app = builder.Build();

// Configure HTTP pipeline
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseRouting();
app.UseAuthorization();

app.MapStaticAssets();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}")
    .WithStaticAssets();

app.Run();
""")

print("LinkSupplyDbContext.cs created successfully.")
print("Program.cs configured successfully.")
