using Microsoft.AspNetCore.Authorization;
using LinkSupply.Domain.Entities;
using LinkSupply.Domain.Enums;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Admin;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Web.Controllers;

[Authorize(Roles = "Admin")]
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
