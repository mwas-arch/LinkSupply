from pathlib import Path
import sys

root = Path(__file__).parent
domain = root / "src/LinkSupply.Domain"
web = root / "src/LinkSupply.Web"

product_file = domain / "Entities/Product.cs"

if not product_file.exists():
    sys.exit("Product.cs was not found. Run this from the LinkSupply project root.")

product_file.write_text("""
using LinkSupply.Domain.Enums;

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

    public int? SupplierId { get; set; }
    public Supplier? Supplier { get; set; }

    public SupplierAvailabilityStatus SupplierAvailability { get; set; } =
        SupplierAvailabilityStatus.PendingConfirmation;

    public DateTime? SupplierLastCheckedAtUtc { get; set; }

    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime? UpdatedAtUtc { get; set; }
}
""".strip() + "\n")

print("Updated Product entity.")

models = web / "Models/Catalogue"
controllers = web / "Controllers"
views = web / "Views/Products"

for folder in (models, controllers, views):
    folder.mkdir(parents=True, exist_ok=True)

files = {
    models / "ProductCatalogueViewModel.cs": """
using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Catalogue;

public class ProductCatalogueViewModel
{
    public IReadOnlyList<ProductCardViewModel> Products { get; set; } =
        new List<ProductCardViewModel>();

    public IReadOnlyList<CategoryFilterViewModel> Categories { get; set; } =
        new List<CategoryFilterViewModel>();

    public string? SearchTerm { get; set; }
    public int? SelectedCategoryId { get; set; }
}

public class ProductCardViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string SKU { get; set; } = string.Empty;
    public decimal Price { get; set; }
    public string? ImageUrl { get; set; }
    public string CategoryName { get; set; } = string.Empty;
    public SupplierAvailabilityStatus Availability { get; set; }

    public string AvailabilityLabel => Availability switch
    {
        SupplierAvailabilityStatus.Available => "Available",
        SupplierAvailabilityStatus.Unavailable => "Currently unavailable",
        _ => "Awaiting confirmation"
    };

    public string AvailabilityClass => Availability switch
    {
        SupplierAvailabilityStatus.Available => "text-bg-success",
        SupplierAvailabilityStatus.Unavailable => "text-bg-danger",
        _ => "text-bg-warning"
    };
}

public class CategoryFilterViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
}
""",

    models / "ProductDetailsViewModel.cs": """
using LinkSupply.Domain.Enums;

namespace LinkSupply.Web.Models.Catalogue;

public class ProductDetailsViewModel
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string SKU { get; set; } = string.Empty;
    public string? Description { get; set; }
    public decimal Price { get; set; }
    public string? ImageUrl { get; set; }
    public string CategoryName { get; set; } = string.Empty;
    public string? SupplierName { get; set; }
    public SupplierAvailabilityStatus Availability { get; set; }

    public string AvailabilityLabel => Availability switch
    {
        SupplierAvailabilityStatus.Available => "Available",
        SupplierAvailabilityStatus.Unavailable => "Currently unavailable",
        _ => "Awaiting supplier confirmation"
    };

    public string AvailabilityClass => Availability switch
    {
        SupplierAvailabilityStatus.Available => "text-bg-success",
        SupplierAvailabilityStatus.Unavailable => "text-bg-danger",
        _ => "text-bg-warning"
    };
}
""",

    controllers / "ProductsController.cs": """
using LinkSupply.Domain.Entities;
using LinkSupply.Domain.Enums;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Catalogue;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Web.Controllers;

public class ProductsController : Controller
{
    private readonly LinkSupplyDbContext _db;

    public ProductsController(LinkSupplyDbContext db)
    {
        _db = db;
    }

    public async Task<IActionResult> Index(
        string? search,
        int? categoryId)
    {
        IQueryable<Product> query = _db.Products
            .AsNoTracking()
            .Include(p => p.Category)
            .Where(p => p.IsActive);

        if (!string.IsNullOrWhiteSpace(search))
        {
            var term = search.Trim();

            query = query.Where(p =>
                p.Name.Contains(term) ||
                p.SKU.Contains(term) ||
                (p.Description != null && p.Description.Contains(term)));
        }

        if (categoryId.HasValue)
        {
            query = query.Where(p => p.CategoryId == categoryId.Value);
        }

        var products = await query
            .OrderBy(p => p.Name)
            .Select(p => new ProductCardViewModel
            {
                Id = p.Id,
                Name = p.Name,
                SKU = p.SKU,
                Price = p.Price,
                ImageUrl = p.ImageUrl,
                CategoryName = p.Category.Name,
                Availability = p.SupplierAvailability
            })
            .ToListAsync();

        var categories = await _db.Categories
            .AsNoTracking()
            .Where(c => c.IsActive)
            .OrderBy(c => c.Name)
            .Select(c => new CategoryFilterViewModel
            {
                Id = c.Id,
                Name = c.Name
            })
            .ToListAsync();

        return View(new ProductCatalogueViewModel
        {
            Products = products,
            Categories = categories,
            SearchTerm = search,
            SelectedCategoryId = categoryId
        });
    }

    public async Task<IActionResult> Details(int id)
    {
        var product = await _db.Products
            .AsNoTracking()
            .Where(p => p.Id == id && p.IsActive)
            .Select(p => new ProductDetailsViewModel
            {
                Id = p.Id,
                Name = p.Name,
                SKU = p.SKU,
                Description = p.Description,
                Price = p.Price,
                ImageUrl = p.ImageUrl,
                CategoryName = p.Category.Name,
                SupplierName = p.Supplier != null
                    ? p.Supplier.BusinessName
                    : null,
                Availability = p.SupplierAvailability
            })
            .FirstOrDefaultAsync();

        if (product == null)
        {
            return NotFound();
        }

        return View(product);
    }
}
""",

    views / "Index.cshtml": """
@model LinkSupply.Web.Models.Catalogue.ProductCatalogueViewModel

@{
    ViewData["Title"] = "Networking Products";
}

<div class="container py-4">
    <div class="mb-4">
        <h1 class="fw-bold">Networking Products</h1>
        <p class="text-muted">
            Routers, switches, networking cables and connectivity equipment.
        </p>
    </div>

    <form method="get" asp-controller="Products" asp-action="Index"
          class="row g-2 mb-4">
        <div class="col-md-6">
            <input type="search" name="search"
                   value="@Model.SearchTerm"
                   class="form-control"
                   placeholder="Search products or SKU..." />
        </div>

        <div class="col-md-4">
            <select name="categoryId" class="form-select">
                <option value="">All categories</option>
                @foreach (var category in Model.Categories)
                {
                    <option value="@category.Id"
                            selected="@(Model.SelectedCategoryId == category.Id)">
                        @category.Name
                    </option>
                }
            </select>
        </div>

        <div class="col-md-2">
            <button type="submit" class="btn btn-primary w-100">
                Search
            </button>
        </div>
    </form>

    @if (!Model.Products.Any())
    {
        <div class="alert alert-info">
            No products were found. Please try another search.
        </div>
    }
    else
    {
        <div class="row g-4">
            @foreach (var product in Model.Products)
            {
                <div class="col-12 col-sm-6 col-lg-4 col-xl-3">
                    <div class="card h-100 shadow-sm">
                        @if (!string.IsNullOrWhiteSpace(product.ImageUrl))
                        {
                            <img src="@product.ImageUrl"
                                 class="card-img-top"
                                 alt="@product.Name"
                                 style="height:190px; object-fit:contain; padding:12px;" />
                        }
                        else
                        {
                            <div class="bg-light d-flex align-items-center justify-content-center"
                                 style="height:190px;">
                                <span class="text-muted">Product image coming soon</span>
                            </div>
                        }

                        <div class="card-body d-flex flex-column">
                            <small class="text-muted">@product.CategoryName</small>

                            <h5 class="card-title mt-1">@product.Name</h5>

                            <small class="text-muted mb-2">
                                SKU: @product.SKU
                            </small>

                            <h5 class="fw-bold mt-auto">
                                KES @product.Price.ToString("N2")
                            </h5>

                            <div class="mb-3">
                                <span class="badge @product.AvailabilityClass">
                                    @product.AvailabilityLabel
                                </span>
                            </div>

                            <a asp-controller="Products"
                               asp-action="Details"
                               asp-route-id="@product.Id"
                               class="btn btn-outline-primary">
                                View details
                            </a>
                        </div>
                    </div>
                </div>
            }
        </div>
    }
</div>
""",

    views / "Details.cshtml": """
@model LinkSupply.Web.Models.Catalogue.ProductDetailsViewModel

@{
    ViewData["Title"] = Model.Name;
}

<div class="container py-4">
    <p>
        <a asp-controller="Products" asp-action="Index">
            &larr; Back to products
        </a>
    </p>

    <div class="row g-4 mt-2">
        <div class="col-md-6">
            @if (!string.IsNullOrWhiteSpace(Model.ImageUrl))
            {
                <img src="@Model.ImageUrl"
                     alt="@Model.Name"
                     class="img-fluid rounded border p-3"
                     style="max-height:450px; width:100%; object-fit:contain;" />
            }
            else
            {
                <div class="bg-light rounded border d-flex align-items-center justify-content-center"
                     style="height:350px;">
                    <span class="text-muted">Product image coming soon</span>
                </div>
            }
        </div>

        <div class="col-md-6">
            <small class="text-muted">@Model.CategoryName</small>

            <h1 class="fw-bold mt-2">@Model.Name</h1>

            <p class="text-muted">SKU: @Model.SKU</p>

            <h2 class="fw-bold my-4">
                KES @Model.Price.ToString("N2")
            </h2>

            <p>
                <span class="badge @Model.AvailabilityClass">
                    @Model.AvailabilityLabel
                </span>
            </p>

            <p class="mt-4">
                @Model.Description
            </p>

            @if (Model.Availability == LinkSupply.Domain.Enums.SupplierAvailabilityStatus.Available)
            {
                <p class="text-muted">
                    Supplier availability has been confirmed.
                    Contact us to proceed with an order.
                </p>
            }
            else
            {
                <p class="text-muted">
                    Availability must be confirmed with the supplier
                    before an order can proceed.
                </p>
            }

            <div class="alert alert-light border">
                Prices and availability are subject to confirmation
                before order acceptance.
            </div>
        </div>
    </div>
</div>
"""
}

for path, content in files.items():
    if path.exists():
        print(f"Skipped existing file to avoid overwriting: {path.relative_to(root)}")
        continue

    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Created: {path.relative_to(root)}")

print("\\nProduct catalogue files generated.")
