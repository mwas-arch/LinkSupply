from pathlib import Path

root = Path("src/LinkSupply.Web")

files = {
"Models/Admin/ProductAdminViewModel.cs": r'''using System.ComponentModel.DataAnnotations;
using LinkSupply.Domain.Enums;
using Microsoft.AspNetCore.Mvc.Rendering;

namespace LinkSupply.Web.Models.Admin;

public class ProductAdminViewModel
{
    public int Id { get; set; }

    [Required, StringLength(80)]
    public string SKU { get; set; } = string.Empty;

    [Required, StringLength(200)]
    public string Name { get; set; } = string.Empty;

    [StringLength(2000)]
    public string? Description { get; set; }

    [Range(typeof(decimal), "0.01", "999999999")]
    public decimal Price { get; set; }

    [StringLength(1000)]
    [Url]
    [Display(Name = "Image URL")]
    public string? ImageUrl { get; set; }

    [Range(1, int.MaxValue, ErrorMessage = "Select a category.")]
    [Display(Name = "Category")]
    public int CategoryId { get; set; }

    [Display(Name = "Supplier")]
    public int? SupplierId { get; set; }

    [Display(Name = "Supplier availability")]
    public SupplierAvailabilityStatus SupplierAvailability { get; set; }
        = SupplierAvailabilityStatus.PendingConfirmation;

    [Display(Name = "Active product")]
    public bool IsActive { get; set; } = true;

    public List<SelectListItem> Categories { get; set; } = [];
    public List<SelectListItem> Suppliers { get; set; } = [];
}
''',

"Controllers/AdminProductsController.cs": r'''using LinkSupply.Domain.Entities;
using LinkSupply.Domain.Enums;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Admin;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Web.Controllers;

public class AdminProductsController : Controller
{
    private readonly LinkSupplyDbContext _db;

    public AdminProductsController(LinkSupplyDbContext db)
    {
        _db = db;
    }

    public async Task<IActionResult> Index()
    {
        var products = await _db.Products
            .Include(p => p.Category)
            .Include(p => p.Supplier)
            .OrderBy(p => p.Name)
            .ToListAsync();

        return View(products);
    }

    public async Task<IActionResult> Create()
    {
        var model = new ProductAdminViewModel();
        await LoadDropdowns(model);
        return View(model);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(ProductAdminViewModel model)
    {
        if (await _db.Products.AnyAsync(p => p.SKU == model.SKU.Trim()))
            ModelState.AddModelError(nameof(model.SKU), "This SKU already exists.");

        if (!await _db.Categories.AnyAsync(c => c.Id == model.CategoryId && c.IsActive))
            ModelState.AddModelError(nameof(model.CategoryId), "Select an active category.");

        if (model.SupplierId.HasValue &&
            !await _db.Suppliers.AnyAsync(s => s.Id == model.SupplierId && s.IsActive))
            ModelState.AddModelError(nameof(model.SupplierId), "Select an active supplier.");

        if (!ModelState.IsValid)
        {
            await LoadDropdowns(model);
            return View(model);
        }

        var product = new Product
        {
            SKU = model.SKU.Trim(),
            Name = model.Name.Trim(),
            Description = model.Description?.Trim(),
            Price = model.Price,
            ImageUrl = model.ImageUrl?.Trim(),
            CategoryId = model.CategoryId,
            SupplierId = model.SupplierId,
            SupplierAvailability = model.SupplierAvailability,
            IsActive = model.IsActive
        };

        _db.Products.Add(product);
        await _db.SaveChangesAsync();

        TempData["Success"] = "Product created successfully.";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Edit(int id)
    {
        var product = await _db.Products.FindAsync(id);
        if (product == null)
            return NotFound();

        var model = new ProductAdminViewModel
        {
            Id = product.Id,
            SKU = product.SKU,
            Name = product.Name,
            Description = product.Description,
            Price = product.Price,
            ImageUrl = product.ImageUrl,
            CategoryId = product.CategoryId,
            SupplierId = product.SupplierId,
            SupplierAvailability = product.SupplierAvailability,
            IsActive = product.IsActive
        };

        await LoadDropdowns(model);
        return View(model);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(int id, ProductAdminViewModel model)
    {
        if (id != model.Id)
            return BadRequest();

        if (await _db.Products.AnyAsync(p =>
            p.Id != id && p.SKU == model.SKU.Trim()))
            ModelState.AddModelError(nameof(model.SKU), "This SKU already exists.");

        if (!await _db.Categories.AnyAsync(c => c.Id == model.CategoryId && c.IsActive))
            ModelState.AddModelError(nameof(model.CategoryId), "Select an active category.");

        if (model.SupplierId.HasValue &&
            !await _db.Suppliers.AnyAsync(s => s.Id == model.SupplierId && s.IsActive))
            ModelState.AddModelError(nameof(model.SupplierId), "Select an active supplier.");

        if (!ModelState.IsValid)
        {
            await LoadDropdowns(model);
            return View(model);
        }

        var product = await _db.Products.FindAsync(id);
        if (product == null)
            return NotFound();

        product.SKU = model.SKU.Trim();
        product.Name = model.Name.Trim();
        product.Description = model.Description?.Trim();
        product.Price = model.Price;
        product.ImageUrl = model.ImageUrl?.Trim();
        product.CategoryId = model.CategoryId;
        product.SupplierId = model.SupplierId;
        product.SupplierAvailability = model.SupplierAvailability;
        product.IsActive = model.IsActive;
        product.UpdatedAtUtc = DateTime.UtcNow;

        if (product.SupplierAvailability != SupplierAvailabilityStatus.PendingConfirmation)
            product.SupplierLastCheckedAtUtc = DateTime.UtcNow;

        await _db.SaveChangesAsync();

        TempData["Success"] = "Product updated successfully.";
        return RedirectToAction(nameof(Index));
    }

    private async Task LoadDropdowns(ProductAdminViewModel model)
    {
        model.Categories = await _db.Categories
            .Where(c => c.IsActive)
            .OrderBy(c => c.Name)
            .Select(c => new SelectListItem(c.Name, c.Id.ToString()))
            .ToListAsync();

        model.Suppliers = await _db.Suppliers
            .Where(s => s.IsActive)
            .OrderBy(s => s.BusinessName)
            .Select(s => new SelectListItem(s.BusinessName, s.Id.ToString()))
            .ToListAsync();

        model.Suppliers.Insert(0, new SelectListItem("No supplier assigned", ""));
    }
}
''',

"Views/AdminProducts/Index.cshtml": r'''@model IEnumerable<LinkSupply.Domain.Entities.Product>
@using LinkSupply.Domain.Enums

@{
    ViewData["Title"] = "Product Management";
}

<div class="d-flex justify-content-between align-items-center mb-4">
    <div>
        <h1>Product Management</h1>
        <p class="text-muted">Manage your store catalogue.</p>
    </div>
    <a asp-action="Create" class="btn btn-primary">Add Product</a>
</div>

@if (TempData["Success"] != null)
{
    <div class="alert alert-success">@TempData["Success"]</div>
}

<div class="card shadow-sm">
    <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
                <tr>
                    <th>Product</th>
                    <th>SKU</th>
                    <th>Category</th>
                    <th>Price</th>
                    <th>Supplier</th>
                    <th>Availability</th>
                    <th>Status</th>
                    <th></th>
                </tr>
            </thead>
            <tbody>
            @if (!Model.Any())
            {
                <tr><td colspan="8" class="text-center py-4">
                    No products have been added yet.
                </td></tr>
            }
            else
            {
                @foreach (var product in Model)
                {
                    <tr>
                        <td class="fw-semibold">@product.Name</td>
                        <td>@product.SKU</td>
                        <td>@product.Category.Name</td>
                        <td>KES @product.Price.ToString("N2")</td>
                        <td>@(product.Supplier?.BusinessName ?? "Not assigned")</td>
                        <td>
                            @switch (product.SupplierAvailability)
                            {
                                case SupplierAvailabilityStatus.Available:
                                    <span class="badge text-bg-success">Available</span>
                                    break;
                                case SupplierAvailabilityStatus.Unavailable:
                                    <span class="badge text-bg-danger">Unavailable</span>
                                    break;
                                default:
                                    <span class="badge text-bg-warning">Awaiting confirmation</span>
                                    break;
                            }
                        </td>
                        <td>
                            @(product.IsActive ? "Active" : "Inactive")
                        </td>
                        <td>
                            <a asp-action="Edit" asp-route-id="@product.Id"
                               class="btn btn-sm btn-outline-primary">Edit</a>
                        </td>
                    </tr>
                }
            }
            </tbody>
        </table>
    </div>
</div>
''',

"Views/AdminProducts/Create.cshtml": r'''@model LinkSupply.Web.Models.Admin.ProductAdminViewModel
@using LinkSupply.Domain.Enums

@{
    ViewData["Title"] = "Add Product";
}

<h1>Add Product</h1>
<p class="text-muted">Enter the product information below.</p>

<partial name="_ProductForm" model="Model" />
''',

"Views/AdminProducts/Edit.cshtml": r'''@model LinkSupply.Web.Models.Admin.ProductAdminViewModel
@using LinkSupply.Domain.Enums

@{
    ViewData["Title"] = "Edit Product";
}

<h1>Edit Product</h1>
<p class="text-muted">Update product information.</p>

<partial name="_ProductForm" model="Model" />
''',

"Views/AdminProducts/_ProductForm.cshtml": r'''@model LinkSupply.Web.Models.Admin.ProductAdminViewModel
@using LinkSupply.Domain.Enums

<div class="card shadow-sm">
    <div class="card-body">
        <form asp-action="@(Model.Id == 0 ? "Create" : "Edit")"
              asp-route-id="@Model.Id" method="post">

            <input asp-for="Id" type="hidden" />
            <div asp-validation-summary="ModelOnly" class="text-danger mb-3"></div>

            <div class="row">
                <div class="col-md-6 mb-3">
                    <label asp-for="Name" class="form-label"></label>
                    <input asp-for="Name" class="form-control" />
                    <span asp-validation-for="Name" class="text-danger"></span>
                </div>

                <div class="col-md-6 mb-3">
                    <label asp-for="SKU" class="form-label"></label>
                    <input asp-for="SKU" class="form-control" />
                    <span asp-validation-for="SKU" class="text-danger"></span>
                </div>

                <div class="col-md-6 mb-3">
                    <label asp-for="Price" class="form-label">Price (KES)</label>
                    <input asp-for="Price" type="number" step="0.01"
                           min="0.01" class="form-control" />
                    <span asp-validation-for="Price" class="text-danger"></span>
                </div>

                <div class="col-md-6 mb-3">
                    <label asp-for="CategoryId" class="form-label"></label>
                    <select asp-for="CategoryId" asp-items="Model.Categories"
                            class="form-select">
                        <option value="">Select category</option>
                    </select>
                    <span asp-validation-for="CategoryId" class="text-danger"></span>
                </div>

                <div class="col-md-6 mb-3">
                    <label asp-for="SupplierId" class="form-label"></label>
                    <select asp-for="SupplierId" asp-items="Model.Suppliers"
                            class="form-select"></select>
                    <span asp-validation-for="SupplierId" class="text-danger"></span>
                </div>

                <div class="col-md-6 mb-3">
                    <label asp-for="SupplierAvailability" class="form-label"></label>
                    <select asp-for="SupplierAvailability"
                            asp-items="Html.GetEnumSelectList<SupplierAvailabilityStatus>()"
                            class="form-select"></select>
                </div>

                <div class="col-12 mb-3">
                    <label asp-for="ImageUrl" class="form-label"></label>
                    <input asp-for="ImageUrl" class="form-control"
                           placeholder="https://example.com/product-image.jpg" />
                    <span asp-validation-for="ImageUrl" class="text-danger"></span>
                </div>

                <div class="col-12 mb-3">
                    <label asp-for="Description" class="form-label"></label>
                    <textarea asp-for="Description" rows="4"
                              class="form-control"></textarea>
                    <span asp-validation-for="Description" class="text-danger"></span>
                </div>

                <div class="col-12 mb-3 form-check ms-2">
                    <input asp-for="IsActive" class="form-check-input" />
                    <label asp-for="IsActive" class="form-check-label"></label>
                </div>
            </div>

            <button type="submit" class="btn btn-primary">
                @(Model.Id == 0 ? "Save Product" : "Update Product")
            </button>
            <a asp-action="Index" class="btn btn-outline-secondary">Cancel</a>
        </form>
    </div>
</div>

@section Scripts {
    <partial name="_ValidationScriptsPartial" />
}
'''
}

for relative, content in files.items():
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"Created: {path}")

layout_path = root / "Views/Shared/_Layout.cshtml"
layout = layout_path.read_text(encoding="utf-8")

if 'asp-controller="AdminProducts"' not in layout:
    marker = '<a class="nav-link text-dark" asp-controller="Products" asp-action="Index">Products</a>'
    if marker in layout:
        link = marker + '''
        <a class="nav-link text-dark" asp-controller="AdminProducts" asp-action="Index">Manage Products</a>'''
        layout_path.write_text(layout.replace(marker, link, 1), encoding="utf-8")
        print("Added Manage Products navigation link.")
    else:
        print("WARNING: Could not find Products navigation link.")

print("\\nProduct management files created.")
