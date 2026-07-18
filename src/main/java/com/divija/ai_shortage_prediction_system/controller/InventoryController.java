package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.Inventory;
import com.divija.ai_shortage_prediction_system.service.InventoryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/inventory")
@CrossOrigin(origins = "*")
public class InventoryController {

    @Autowired
    private InventoryService inventoryService;

    // Add Inventory
    @PostMapping
    public Inventory addInventory(@RequestBody Inventory inventory) {
        return inventoryService.addInventory(inventory);
    }

    // Get All Inventory
    @GetMapping
    public List<Inventory> getAllInventory() {
        return inventoryService.getAllInventory();
    }

    // Get Inventory By ID
    @GetMapping("/{id}")
    public Optional<Inventory> getInventoryById(@PathVariable Long id) {
        return inventoryService.getInventoryById(id);
    }

    // Get Inventory By State
    @GetMapping("/state/{stateId}")
    public List<Inventory> getInventoryByState(@PathVariable Long stateId) {
        return inventoryService.getInventoryByState(stateId);
    }

    // Get Inventory By District
    @GetMapping("/district/{districtId}")
    public List<Inventory> getInventoryByDistrict(@PathVariable Long districtId) {
        return inventoryService.getInventoryByDistrict(districtId);
    }

    // Get Inventory By Commodity
    @GetMapping("/commodity/{commodityId}")
    public List<Inventory> getInventoryByCommodity(@PathVariable Long commodityId) {
        return inventoryService.getInventoryByCommodity(commodityId);
    }

    // Update Inventory
    @PutMapping("/{id}")
    public Inventory updateInventory(@PathVariable Long id,
                                     @RequestBody Inventory inventory) {
        return inventoryService.updateInventory(id, inventory);
    }

    // Delete Inventory
    @DeleteMapping("/{id}")
    public String deleteInventory(@PathVariable Long id) {
        inventoryService.deleteInventory(id);
        return "Inventory deleted successfully.";
    }
}