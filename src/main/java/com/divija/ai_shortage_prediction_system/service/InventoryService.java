package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.Inventory;
import com.divija.ai_shortage_prediction_system.repository.InventoryRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class InventoryService {

    @Autowired
    private InventoryRepository inventoryRepository;

    // Add Inventory
    public Inventory addInventory(Inventory inventory) {
        return inventoryRepository.save(inventory);
    }

    // Get All Inventory
    public List<Inventory> getAllInventory() {
        return inventoryRepository.findAll();
    }

    // Get Inventory By ID
    public Optional<Inventory> getInventoryById(Long id) {
        return inventoryRepository.findById(id);
    }

    // Get Inventory By State
    public List<Inventory> getInventoryByState(Long stateId) {
        return inventoryRepository.findByStateId(stateId);
    }

    // Get Inventory By District
    public List<Inventory> getInventoryByDistrict(Long districtId) {
        return inventoryRepository.findByDistrictId(districtId);
    }

    // Get Inventory By Commodity
    public List<Inventory> getInventoryByCommodity(Long commodityId) {
        return inventoryRepository.findByCommodityId(commodityId);
    }

    // Update Inventory
    public Inventory updateInventory(Long id, Inventory updatedInventory) {

        Optional<Inventory> existingInventory = inventoryRepository.findById(id);

        if (existingInventory.isPresent()) {

            Inventory inventory = existingInventory.get();

            inventory.setCommodity(updatedInventory.getCommodity());
            inventory.setState(updatedInventory.getState());
            inventory.setDistrict(updatedInventory.getDistrict());
            inventory.setAvailableStock(updatedInventory.getAvailableStock());
            inventory.setUnit(updatedInventory.getUnit());

            return inventoryRepository.save(inventory);
        }

        return null;
    }

    // Delete Inventory
    public void deleteInventory(Long id) {
        inventoryRepository.deleteById(id);
    }
}