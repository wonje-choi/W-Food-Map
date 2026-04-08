import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public menus: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public dump: number = 20;
    public keyword: string = '';
    public restaurantFilter: string = '';
    public sortBy: string = 'name';
    public sortOrder: string = 'ASC';

    public restaurants: any[] = [];

    public showModal: boolean = false;
    public editMode: boolean = false;
    public form: any = { restaurant_id: '', name: '', price: 0, is_signature: false, description: '' };

    public async ngOnInit() {
        await this.service.init();
        await this.loadRestaurants();
        await this.load();
    }

    public async loadRestaurants() {
        let { code, data } = await wiz.call("restaurants");
        if (code === 200) this.restaurants = data.rows || [];
    }

    public async load() {
        let { code, data } = await wiz.call("list", {
            page: this.page,
            dump: this.dump,
            keyword: this.keyword,
            restaurant_id: this.restaurantFilter,
            sort_by: this.sortBy,
            sort_order: this.sortOrder
        });
        if (code === 200) {
            this.menus = data.rows || [];
            this.total = data.total || 0;
        }
        await this.service.render();
    }

    public async search() {
        this.page = 1;
        await this.load();
    }

    public async filterByRestaurant() {
        this.page = 1;
        await this.load();
    }

    public async toggleSort(field: string) {
        if (this.sortBy === field) {
            this.sortOrder = this.sortOrder === 'ASC' ? 'DESC' : 'ASC';
        } else {
            this.sortBy = field;
            this.sortOrder = 'ASC';
        }
        await this.load();
    }

    public openCreateModal() {
        this.editMode = false;
        this.form = { restaurant_id: this.restaurantFilter || '', name: '', price: 0, is_signature: false, description: '' };
        this.showModal = true;
        this.service.render();
    }

    public openEditModal(menu: any, event?: any) {
        if (event) event.stopPropagation();
        this.editMode = true;
        this.form = { ...menu };
        this.showModal = true;
        this.service.render();
    }

    public async closeModal() {
        this.showModal = false;
        this.form = { restaurant_id: '', name: '', price: 0, is_signature: false, description: '' };
        await this.service.render();
    }

    public async saveMenu() {
        if (!this.form.restaurant_id || !this.form.name?.trim()) {
            await this.service.modal.show({ title: '입력 오류', message: '식당과 메뉴명은 필수입니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }

        let endpoint = this.editMode ? 'update' : 'create';
        let { code, data } = await wiz.call(endpoint, this.form);
        if (code === 200) {
            this.showModal = false;
            await this.load();
        } else {
            await this.service.modal.show({ title: '저장 실패', message: data?.message || '저장에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
    }

    public async deleteMenu(menu: any, event?: any) {
        if (event) event.stopPropagation();
        let res = await this.service.modal.show({
            title: '삭제 확인',
            message: `'${menu.name}' 메뉴를 삭제하시겠습니까?`,
            action: '삭제',
            status: 'error',
            actionBtn: 'error'
        });
        if (!res) return;
        let { code } = await wiz.call("delete", { id: menu.id });
        if (code === 200) await this.load();
    }

    public async bulkDeleteByRestaurant() {
        if (!this.restaurantFilter) return;
        let rname = this.restaurants.find(r => r.id === this.restaurantFilter)?.name || '';
        let res = await this.service.modal.show({
            title: '일괄 삭제',
            message: `'${rname}'의 모든 메뉴를 삭제하시겠습니까?`,
            action: '전체 삭제',
            status: 'error',
            actionBtn: 'error'
        });
        if (!res) return;
        let { code } = await wiz.call("bulk_delete", { restaurant_id: this.restaurantFilter });
        if (code === 200) await this.load();
    }

    public async prevPage() {
        if (this.page > 1) { this.page--; await this.load(); }
    }

    public async nextPage() {
        if (this.page * this.dump < this.total) { this.page++; await this.load(); }
    }

    public formatPrice(price: number) {
        if (!price) return '-';
        return price.toLocaleString() + '원';
    }

    public getRestaurantName(id: string) {
        let r = this.restaurants.find(x => x.id === id);
        return r ? r.name : '알 수 없음';
    }
}
