using Microsoft.AspNetCore.Authorization;
using LinkSupply.Domain.Enums;
using LinkSupply.Domain.Entities;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Admin;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Web.Controllers;

[Authorize(Roles = "Admin")]
public class SuppliersController : Controller
{
    private readonly LinkSupplyDbContext _db;

    public SuppliersController(LinkSupplyDbContext db)
    {
        _db = db;
    }

    public async Task<IActionResult> Index()
    {
        var suppliers = await _db.Suppliers
            .AsNoTracking()
            .OrderBy(s => s.BusinessName)
            .Select(s => new SupplierAdminViewModel
            {
                Id = s.Id,
                BusinessName = s.BusinessName,
                ContactPerson = s.ContactPerson,
                Email = s.Email,
                PhoneNumber = s.PhoneNumber,
                Address = s.Address,
                IsActive = s.IsActive,
                ProductCount = s.Products.Count
            })
            .ToListAsync();

        return View(suppliers);
    }

    public async Task<IActionResult> Products(int id)
    {
        var supplier = await _db.Suppliers
            .AsNoTracking()
            .Where(s => s.Id == id)
            .Select(s => new
            {
                s.Id,
                s.BusinessName,
                s.IsActive
            })
            .FirstOrDefaultAsync();

        if (supplier == null)
            return NotFound();

        var products = await _db.Products
            .AsNoTracking()
            .Where(p => p.SupplierId == id)
            .OrderBy(p => p.Name)
            .Select(p => new SupplierProductItemViewModel
            {
                Id = p.Id,
                SKU = p.SKU,
                Name = p.Name,
                CategoryName = p.Category.Name,
                Price = p.Price,
                Availability =
                    p.SupplierAvailability == SupplierAvailabilityStatus.Available
                        ? "Available"
                        : p.SupplierAvailability == SupplierAvailabilityStatus.Unavailable
                            ? "Currently unavailable"
                            : "Awaiting confirmation",
                AvailabilityStatus = p.SupplierAvailability,
                LastCheckedAtUtc = p.SupplierLastCheckedAtUtc,
                IsActive = p.IsActive
            })
            .ToListAsync();

        var model = new SupplierProductsViewModel
        {
            SupplierId = supplier.Id,
            BusinessName = supplier.BusinessName,
            IsActive = supplier.IsActive,
            Products = products
        };

        return View(model);
    }


    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> UpdateAvailability(
        int supplierId,
        int productId,
        SupplierAvailabilityStatus availability)
    {
        if (!Enum.IsDefined(typeof(SupplierAvailabilityStatus), availability))
            return BadRequest("Invalid supplier availability status.");

        var product = await _db.Products.FirstOrDefaultAsync(p =>
            p.Id == productId && p.SupplierId == supplierId);

        if (product == null)
            return NotFound();

        product.SupplierAvailability = availability;

        if (availability != SupplierAvailabilityStatus.PendingConfirmation)
        {
            product.SupplierLastCheckedAtUtc = DateTime.UtcNow;
        }

        product.UpdatedAtUtc = DateTime.UtcNow;

        await _db.SaveChangesAsync();

        TempData["Success"] = "Supplier availability updated successfully.";
        return RedirectToAction(nameof(Products), new { id = supplierId });
    }

    public IActionResult Create()
    {
        return View(new SupplierAdminViewModel());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(SupplierAdminViewModel model)
    {
        if (!ModelState.IsValid)
            return View(model);

        var supplier = new Supplier
        {
            BusinessName = model.BusinessName.Trim(),
            ContactPerson = model.ContactPerson?.Trim(),
            Email = model.Email?.Trim(),
            PhoneNumber = model.PhoneNumber?.Trim(),
            Address = model.Address?.Trim(),
            Notes = model.Notes?.Trim(),
            IsActive = model.IsActive
        };

        _db.Suppliers.Add(supplier);
        await _db.SaveChangesAsync();

        TempData["Success"] = "Supplier created successfully.";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Edit(int id)
    {
        var supplier = await _db.Suppliers
            .AsNoTracking()
            .FirstOrDefaultAsync(s => s.Id == id);

        if (supplier == null)
            return NotFound();

        var model = new SupplierAdminViewModel
        {
            Id = supplier.Id,
            BusinessName = supplier.BusinessName,
            ContactPerson = supplier.ContactPerson,
            Email = supplier.Email,
            PhoneNumber = supplier.PhoneNumber,
            Address = supplier.Address,
            Notes = supplier.Notes,
            IsActive = supplier.IsActive
        };

        return View(model);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(
        int id,
        SupplierAdminViewModel model)
    {
        if (id != model.Id)
            return BadRequest();

        if (!ModelState.IsValid)
            return View(model);

        var supplier = await _db.Suppliers.FindAsync(id);

        if (supplier == null)
            return NotFound();

        supplier.BusinessName = model.BusinessName.Trim();
        supplier.ContactPerson = model.ContactPerson?.Trim();
        supplier.Email = model.Email?.Trim();
        supplier.PhoneNumber = model.PhoneNumber?.Trim();
        supplier.Address = model.Address?.Trim();
        supplier.Notes = model.Notes?.Trim();
        supplier.IsActive = model.IsActive;

        await _db.SaveChangesAsync();

        TempData["Success"] = "Supplier updated successfully.";
        return RedirectToAction(nameof(Index));
    }
}
