from pathlib import Path

root = Path("src/LinkSupply.Web")

files = {
"Models/Catalogue/CategoryViewModel.cs": r'''using System.ComponentModel.DataAnnotations;

namespace LinkSupply.Web.Models.Catalogue;

public class CategoryViewModel
{
    public int Id { get; set; }

    [Required]
    [StringLength(150)]
    [Display(Name = "Category name")]
    public string Name { get; set; } = string.Empty;

    [StringLength(500)]
    public string? Description { get; set; }

    public bool IsActive { get; set; } = true;
}
''',

"Controllers/CategoriesController.cs": r'''using LinkSupply.Domain.Entities;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Catalogue;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Text;
using System.Text.RegularExpressions;

namespace LinkSupply.Web.Controllers;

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
''',

"Views/Categories/Index.cshtml": r'''@model IEnumerable<LinkSupply.Web.Models.Catalogue.CategoryViewModel>

@{
    ViewData["Title"] = "Categories";
}

<div class="d-flex justify-content-between align-items-center mb-4">
    <div>
        <h1>Categories</h1>
        <p class="text-muted">Manage your product categories.</p>
    </div>
    <a asp-action="Create" class="btn btn-primary">Add Category</a>
</div>

@if (TempData["Success"] != null)
{
    <div class="alert alert-success">@TempData["Success"]</div>
}

<div class="card shadow-sm">
    <div class="table-responsive">
        <table class="table table-hover mb-0">
            <thead class="table-light">
                <tr>
                    <th>Name</th>
                    <th>Description</th>
                    <th>Status</th>
                    <th></th>
                </tr>
            </thead>
            <tbody>
            @if (!Model.Any())
            {
                <tr>
                    <td colspan="4" class="text-center py-4">
                        No categories have been created yet.
                    </td>
                </tr>
            }
            else
            {
                @foreach (var category in Model)
                {
                    <tr>
                        <td class="fw-semibold">@category.Name</td>
                        <td>@category.Description</td>
                        <td>
                            @if (category.IsActive)
                            {
                                <span class="badge text-bg-success">Active</span>
                            }
                            else
                            {
                                <span class="badge text-bg-secondary">Inactive</span>
                            }
                        </td>
                        <td class="text-end">
                            <a asp-action="Edit"
                               asp-route-id="@category.Id"
                               class="btn btn-sm btn-outline-primary">
                                Edit
                            </a>
                        </td>
                    </tr>
                }
            }
            </tbody>
        </table>
    </div>
</div>
''',

"Views/Categories/Create.cshtml": r'''@model LinkSupply.Web.Models.Catalogue.CategoryViewModel

@{
    ViewData["Title"] = "Add Category";
}

<h1>Add Category</h1>
<p class="text-muted">Create a new product category.</p>

<div class="card shadow-sm">
    <div class="card-body">
        <form asp-action="Create" method="post">
            <div asp-validation-summary="ModelOnly" class="text-danger"></div>

            <div class="mb-3">
                <label asp-for="Name" class="form-label"></label>
                <input asp-for="Name" class="form-control" />
                <span asp-validation-for="Name" class="text-danger"></span>
            </div>

            <div class="mb-3">
                <label asp-for="Description" class="form-label"></label>
                <textarea asp-for="Description" class="form-control"
                          rows="3"></textarea>
                <span asp-validation-for="Description"
                      class="text-danger"></span>
            </div>

            <div class="form-check mb-3">
                <input asp-for="IsActive" class="form-check-input" />
                <label asp-for="IsActive" class="form-check-label">
                    Active category
                </label>
            </div>

            <button type="submit" class="btn btn-primary">Save Category</button>
            <a asp-action="Index" class="btn btn-outline-secondary">Cancel</a>
        </form>
    </div>
</div>

@section Scripts {
    <partial name="_ValidationScriptsPartial" />
}
''',

"Views/Categories/Edit.cshtml": r'''@model LinkSupply.Web.Models.Catalogue.CategoryViewModel

@{
    ViewData["Title"] = "Edit Category";
}

<h1>Edit Category</h1>
<p class="text-muted">Update category information.</p>

<div class="card shadow-sm">
    <div class="card-body">
        <form asp-action="Edit" asp-route-id="@Model.Id" method="post">
            <input asp-for="Id" type="hidden" />
            <div asp-validation-summary="ModelOnly" class="text-danger"></div>

            <div class="mb-3">
                <label asp-for="Name" class="form-label"></label>
                <input asp-for="Name" class="form-control" />
                <span asp-validation-for="Name" class="text-danger"></span>
            </div>

            <div class="mb-3">
                <label asp-for="Description" class="form-label"></label>
                <textarea asp-for="Description" class="form-control"
                          rows="3"></textarea>
                <span asp-validation-for="Description"
                      class="text-danger"></span>
            </div>

            <div class="form-check mb-3">
                <input asp-for="IsActive" class="form-check-input" />
                <label asp-for="IsActive" class="form-check-label">
                    Active category
                </label>
            </div>

            <button type="submit" class="btn btn-primary">Update Category</button>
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

if 'asp-controller="Categories"' not in layout:
    marker = '''<li class="nav-item">
                           <a class="nav-link text-dark" asp-area="" asp-controller="Home" asp-action="Privacy">Privacy</a>
                       </li>'''
    replacement = marker + '''
                       <li class="nav-item">
                           <a class="nav-link text-dark" asp-controller="Categories" asp-action="Index">Categories</a>
                       </li>
                       <li class="nav-item">
                           <a class="nav-link text-dark" asp-controller="Products" asp-action="Index">Products</a>
                       </li>'''

    if marker not in layout:
        raise SystemExit("Could not find navigation insertion point. Layout was not changed.")

    layout_path.write_text(layout.replace(marker, replacement), encoding="utf-8")
    print("Updated navigation links.")

print("\\nCategory management files created.")
