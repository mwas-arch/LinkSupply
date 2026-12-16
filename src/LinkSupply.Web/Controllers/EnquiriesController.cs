using Microsoft.AspNetCore.Authorization;
using LinkSupply.Domain.Enums;
using LinkSupply.Infrastructure.Data;
using LinkSupply.Web.Models.Admin;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace LinkSupply.Web.Controllers;

[Authorize(Roles = "Admin")]
public class EnquiriesController : Controller
{
    private readonly LinkSupplyDbContext _db;

    public EnquiriesController(LinkSupplyDbContext db)
    {
        _db = db;
    }

    public async Task<IActionResult> Index()
    {
        var enquiries = await _db.CustomerEnquiries
            .AsNoTracking()
            .OrderByDescending(e => e.CreatedAtUtc)
            .Select(e => new CustomerEnquiryAdminViewModel
            {
                Id = e.Id,
                ProductName = e.Product.Name,
                ProductSKU = e.Product.SKU,
                CustomerName = e.CustomerName,
                Email = e.Email,
                PhoneNumber = e.PhoneNumber,
                Quantity = e.Quantity,
                Message = e.Message,
                Status = e.Status,
                InternalNotes = e.InternalNotes,
                CreatedAtUtc = e.CreatedAtUtc
            })
            .ToListAsync();

        return View(enquiries);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Update(
        int id,
        CustomerEnquiryStatus status,
        string? internalNotes)
    {
        if (!Enum.IsDefined(typeof(CustomerEnquiryStatus), status))
            return BadRequest("Invalid enquiry status.");

        var enquiry = await _db.CustomerEnquiries
            .FirstOrDefaultAsync(e => e.Id == id);

        if (enquiry == null)
            return NotFound();

        enquiry.Status = status;
        enquiry.InternalNotes = string.IsNullOrWhiteSpace(internalNotes)
            ? null
            : internalNotes.Trim();
        enquiry.UpdatedAtUtc = DateTime.UtcNow;

        await _db.SaveChangesAsync();

        TempData["Success"] = "Enquiry updated successfully.";
        return RedirectToAction(nameof(Index));
    }
}
