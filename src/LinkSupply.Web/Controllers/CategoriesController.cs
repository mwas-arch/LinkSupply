using Microsoft.AspNetCore.Authorization;
using LinkSupply.Domain.Entities;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Catalogue;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Text;
using System.Text.RegularExpressions;

namespace LinkSupply.Web.Controllers;

[Authorize(Roles = "Admin")]
public class CategoriesController : Controller
{
    private readonly LinkSupplyDbContext _db;

    public CategoriesController(LinkSupplyDbContext db)
    {
        _db = db;
    }

    public async Task<IActionResult> Index()
    {
        var categories = await _db.Categories
            .OrderBy(c => c.Name)
            .Select(c => new CategoryViewModel
            {
                Id = c.Id,
                Name = c.Name,
                Description = c.Description,
                IsActive = c.IsActive
            })
            .ToListAsync();

        return View(categories);
    }

    public IActionResult Create()
    {
        return View(new CategoryViewModel());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(CategoryViewModel model)
    {
        if (!ModelState.IsValid)
            return View(model);

        var slug = GenerateSlug(model.Name);

        if (await _db.Categories.AnyAsync(c => c.Slug == slug))
        {
            ModelState.AddModelError(nameof(model.Name),
                "A category with this name already exists.");
            return View(model);
        }

        var category = new Category
        {
            Name = model.Name.Trim(),
            Slug = slug,
            Description = model.Description?.Trim(),
            IsActive = model.IsActive
        };

        _db.Categories.Add(category);
        await _db.SaveChangesAsync();

        TempData["Success"] = "Category created successfully.";
        return RedirectToAction(nameof(Index));
    }

    public async Task<IActionResult> Edit(int id)
    {
        var category = await _db.Categories.FindAsync(id);

        if (category == null)
            return NotFound();

        return View(new CategoryViewModel
        {
            Id = category.Id,
            Name = category.Name,
            Description = category.Description,
            IsActive = category.IsActive
        });
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(int id, CategoryViewModel model)
    {
        if (id != model.Id)
            return BadRequest();

        if (!ModelState.IsValid)
            return View(model);

        var category = await _db.Categories.FindAsync(id);

        if (category == null)
            return NotFound();

        var slug = GenerateSlug(model.Name);

        if (await _db.Categories.AnyAsync(c =>
                c.Id != id && c.Slug == slug))
        {
            ModelState.AddModelError(nameof(model.Name),
                "A category with this name already exists.");
            return View(model);
        }

        category.Name = model.Name.Trim();
        category.Slug = slug;
        category.Description = model.Description?.Trim();
        category.IsActive = model.IsActive;

        await _db.SaveChangesAsync();

        TempData["Success"] = "Category updated successfully.";
        return RedirectToAction(nameof(Index));
    }

    private static string GenerateSlug(string value)
    {
        var normalized = value.Trim().ToLowerInvariant()
            .Normalize(NormalizationForm.FormD);

        var builder = new StringBuilder();

        foreach (var character in normalized)
        {
            if (System.Globalization.CharUnicodeInfo
                .GetUnicodeCategory(character) ==
                System.Globalization.UnicodeCategory.NonSpacingMark)
                continue;

            builder.Append(char.IsLetterOrDigit(character)
                ? character
                : '-');
        }

        return Regex.Replace(builder.ToString(), "-+", "-").Trim('-');
    }
}
