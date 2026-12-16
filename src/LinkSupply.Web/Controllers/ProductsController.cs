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

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> SubmitEnquiry(
        CustomerEnquiryCreateViewModel model)
    {
        if (!ModelState.IsValid)
        {
            TempData["EnquiryError"] =
                "Please check your details and try again.";
            return RedirectToAction(nameof(Details), new { id = model.ProductId });
        }

        var product = await _db.Products
            .AsNoTracking()
            .FirstOrDefaultAsync(p => p.Id == model.ProductId && p.IsActive);

        if (product == null)
            return NotFound();

        var enquiry = new CustomerEnquiry
        {
            ProductId = product.Id,
            CustomerName = model.CustomerName.Trim(),
            Email = model.Email.Trim(),
            PhoneNumber = string.IsNullOrWhiteSpace(model.PhoneNumber)
                ? null
                : model.PhoneNumber.Trim(),
            Quantity = model.Quantity,
            Message = string.IsNullOrWhiteSpace(model.Message)
                ? null
                : model.Message.Trim(),
            Status = CustomerEnquiryStatus.New,
            CreatedAtUtc = DateTime.UtcNow
        };

        _db.CustomerEnquiries.Add(enquiry);
        await _db.SaveChangesAsync();

        TempData["EnquirySuccess"] =
            "Your enquiry has been submitted. We will contact you after checking availability.";

        return RedirectToAction(nameof(Details), new { id = product.Id });
    }
}
