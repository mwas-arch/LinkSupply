from pathlib import Path
import shutil
import sys

root = Path(__file__).parent

domain = root / "src/LinkSupply.Domain"
infrastructure = root / "src/LinkSupply.Infrastructure"

if not (domain / "LinkSupply.Domain.csproj").exists():
    sys.exit("Run this script from the LinkSupply project root.")

entities = domain / "Entities"
enums = domain / "Enums"
data = infrastructure / "Data"

for folder in (entities, enums, data):
    folder.mkdir(parents=True, exist_ok=True)

files = {
    entities / "Category.cs": """
namespace LinkSupply.Domain.Entities;

public class Category
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string Slug { get; set; } = string.Empty;
    public string? Description { get; set; }
    public bool IsActive { get; set; } = true;
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;

    public ICollection<Product> Products { get; set; } = new List<Product>();
}
""",
    entities / "Product.cs": """
namespace LinkSupply.Domain.Entities;

public class Product
{
    public int Id { get; set; }
    public string SKU { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string? Description { get; set; }
    public decimal Price { get; set; }
    public string? ImageUrl { get; set; }
    public bool IsActive { get; set; } = true;

    public int CategoryId { get; set; }
    public Category Category { get; set; } = null!;

    // Optional primary supplier for this product.
    public int? SupplierId { get; set; }
    public Supplier? Supplier { get; set; }

    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime? UpdatedAtUtc { get; set; }
}
""",
    entities / "Supplier.cs": """
namespace LinkSupply.Domain.Entities;

public class Supplier
{
    public int Id { get; set; }
    public string BusinessName { get; set; } = string.Empty;
    public string? ContactPerson { get; set; }
    public string? Email { get; set; }
    public string? PhoneNumber { get; set; }
    public string? Address { get; set; }
    public string? Notes { get; set; }
    public bool IsActive { get; set; } = true;
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;

    public ICollection<Product> Products { get; set; } = new List<Product>();
}
""",
    entities / "Customer.cs": """
namespace LinkSupply.Domain.Entities;

public class Customer
{
    public int Id { get; set; }
    public string FullName { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public string? PhoneNumber { get; set; }
    public string? DeliveryAddress { get; set; }
    public string? Town { get; set; }
    public string? County { get; set; }
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;

    public ICollection<Order> Orders { get; set; } = new List<Order>();
}
""",
    enums / "OrderStatus.cs": """
namespace LinkSupply.Domain.Enums;

public enum OrderStatus
{
    AwaitingSupplierConfirmation = 0,
    Confirmed = 1,
    AwaitingPayment = 2,
    Processing = 3,
    Shipped = 4,
    Delivered = 5,
    Cancelled = 6
}
""",
    enums / "PaymentStatus.cs": """
namespace LinkSupply.Domain.Enums;

public enum PaymentStatus
{
    Pending = 0,
    Paid = 1,
    Failed = 2,
    Refunded = 3
}
""",
    enums / "SupplierAvailabilityStatus.cs": """
namespace LinkSupply.Domain.Enums;

public enum SupplierAvailabilityStatus
{
    PendingConfirmation = 0,
    Available = 1,
    Unavailable = 2
}
""",
    entities / "Order.cs": """
using LinkSupply.Domain.Enums;

namespace LinkSupply.Domain.Entities;

public class Order
{
    public int Id { get; set; }
    public string OrderNumber { get; set; } = string.Empty;

    public int CustomerId { get; set; }
    public Customer Customer { get; set; } = null!;

    public OrderStatus Status { get; set; } =
        OrderStatus.AwaitingSupplierConfirmation;

    public PaymentStatus PaymentStatus { get; set; } =
        PaymentStatus.Pending;

    public decimal Subtotal { get; set; }
    public decimal DeliveryFee { get; set; }
    public decimal TotalAmount { get; set; }

    public string? DeliveryNotes { get; set; }
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime? UpdatedAtUtc { get; set; }

    public ICollection<OrderItem> Items { get; set; } = new List<OrderItem>();
}
""",
    entities / "OrderItem.cs": """
using LinkSupply.Domain.Enums;

namespace LinkSupply.Domain.Entities;

public class OrderItem
{
    public int Id { get; set; }

    public int OrderId { get; set; }
    public Order Order { get; set; } = null!;

    public int ProductId { get; set; }
    public Product Product { get; set; } = null!;

    // Preserve product details and price at the time of ordering.
    public string ProductName { get; set; } = string.Empty;
    public string ProductSKU { get; set; } = string.Empty;
    public decimal UnitPrice { get; set; }
    public int Quantity { get; set; }
    public decimal LineTotal { get; set; }

    public SupplierAvailabilityStatus SupplierAvailability { get; set; } =
        SupplierAvailabilityStatus.PendingConfirmation;

    public DateTime? SupplierConfirmedAtUtc { get; set; }
}
""",
}

for path, content in files.items():
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Created: {path.relative_to(root)}")

context_file = data / "LinkSupplyDbContext.cs"

context_code = """
using LinkSupply.Domain.Entities;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Infrastructure.Data;

public class LinkSupplyDbContext : DbContext
{
    public LinkSupplyDbContext(DbContextOptions<LinkSupplyDbContext> options)
        : base(options)
    {
    }

    public DbSet<Category> Categories => Set<Category>();
    public DbSet<Product> Products => Set<Product>();
    public DbSet<Supplier> Suppliers => Set<Supplier>();
    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<OrderItem> OrderItems => Set<OrderItem>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        modelBuilder.Entity<Category>(entity =>
        {
            entity.Property(x => x.Name).HasMaxLength(150).IsRequired();
            entity.Property(x => x.Slug).HasMaxLength(160).IsRequired();
            entity.HasIndex(x => x.Slug).IsUnique();
        });

        modelBuilder.Entity<Product>(entity =>
        {
            entity.Property(x => x.SKU).HasMaxLength(80).IsRequired();
            entity.Property(x => x.Name).HasMaxLength(200).IsRequired();
            entity.Property(x => x.Price).HasPrecision(18, 2);
            entity.Property(x => x.ImageUrl).HasMaxLength(1000);
            entity.HasIndex(x => x.SKU).IsUnique();

            entity.HasOne(x => x.Category)
                .WithMany(x => x.Products)
                .HasForeignKey(x => x.CategoryId)
                .OnDelete(DeleteBehavior.Restrict);

            entity.HasOne(x => x.Supplier)
                .WithMany(x => x.Products)
                .HasForeignKey(x => x.SupplierId)
                .OnDelete(DeleteBehavior.SetNull);
        });

        modelBuilder.Entity<Supplier>(entity =>
        {
            entity.Property(x => x.BusinessName).HasMaxLength(200).IsRequired();
            entity.Property(x => x.Email).HasMaxLength(256);
            entity.Property(x => x.PhoneNumber).HasMaxLength(30);
        });

        modelBuilder.Entity<Customer>(entity =>
        {
            entity.Property(x => x.FullName).HasMaxLength(200).IsRequired();
            entity.Property(x => x.Email).HasMaxLength(256).IsRequired();
            entity.Property(x => x.PhoneNumber).HasMaxLength(30);
            entity.HasIndex(x => x.Email);
        });

        modelBuilder.Entity<Order>(entity =>
        {
            entity.Property(x => x.OrderNumber).HasMaxLength(50).IsRequired();
            entity.HasIndex(x => x.OrderNumber).IsUnique();
            entity.Property(x => x.Subtotal).HasPrecision(18, 2);
            entity.Property(x => x.DeliveryFee).HasPrecision(18, 2);
            entity.Property(x => x.TotalAmount).HasPrecision(18, 2);

            entity.HasOne(x => x.Customer)
                .WithMany(x => x.Orders)
                .HasForeignKey(x => x.CustomerId)
                .OnDelete(DeleteBehavior.Restrict);
        });

        modelBuilder.Entity<OrderItem>(entity =>
        {
            entity.Property(x => x.ProductName).HasMaxLength(200).IsRequired();
            entity.Property(x => x.ProductSKU).HasMaxLength(80).IsRequired();
            entity.Property(x => x.UnitPrice).HasPrecision(18, 2);
            entity.Property(x => x.LineTotal).HasPrecision(18, 2);

            entity.HasOne(x => x.Order)
                .WithMany(x => x.Items)
                .HasForeignKey(x => x.OrderId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasOne(x => x.Product)
                .WithMany()
                .HasForeignKey(x => x.ProductId)
                .OnDelete(DeleteBehavior.Restrict);
        });
    }
}
""".strip() + "\n"

if context_file.exists():
    backup = context_file.with_suffix(".cs.backup")
    index = 1
    while backup.exists():
        backup = context_file.with_suffix(f".cs.backup.{index}")
        index += 1
    shutil.copy2(context_file, backup)
    print(f"Backed up existing context to: {backup.relative_to(root)}")

context_file.write_text(context_code, encoding="utf-8")
print(f"Updated: {context_file.relative_to(root)}")
print("\\nEntity generation completed.")
