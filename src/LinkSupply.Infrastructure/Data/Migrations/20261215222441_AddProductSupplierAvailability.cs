using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace LinkSupply.Infrastructure.Data.Migrations
{
    /// <inheritdoc />
    public partial class AddProductSupplierAvailability : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<int>(
                name: "SupplierAvailability",
                table: "Products",
                type: "int",
                nullable: false,
                defaultValue: 0);

            migrationBuilder.AddColumn<DateTime>(
                name: "SupplierLastCheckedAtUtc",
                table: "Products",
                type: "datetime2",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "SupplierAvailability",
                table: "Products");

            migrationBuilder.DropColumn(
                name: "SupplierLastCheckedAtUtc",
                table: "Products");
        }
    }
}
