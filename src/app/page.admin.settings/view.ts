import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    public categories: any[] = [];
    public regions: any[] = [];
    public tab: string = 'categories';

    public showCategoryForm: boolean = false;
    public categoryForm: any = { id: '', name: '', icon: '' };
    public editCategoryMode: boolean = false;

    public showRegionForm: boolean = false;
    public regionForm: any = { id: '', name: '', lat: 0, lng: 0 };
    public editRegionMode: boolean = false;

    public naverClientId: string = '';
    public naverClientSecret: string = '';

    public selectedRegionId: string = '';

    public currentPassword: string = '';
    public newPassword: string = '';
    public confirmPassword: string = '';

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        await this.loadCategories();
        await this.loadRegions();
        await this.loadNaverConfig();
        await this.service.render();
    }

    public async setTab(tab: string) {
        this.tab = tab;
        await this.service.render();
    }

    public async loadCategories() {
        let res = await wiz.call("categories");
        if (res.code === 200) this.categories = res.data.rows || [];
    }

    public async openCreateCategory() {
        this.categoryForm = { id: '', name: '', icon: '' };
        this.editCategoryMode = false;
        this.showCategoryForm = true;
        await this.service.render();
    }

    public async openEditCategory(c: any) {
        this.categoryForm = { ...c };
        this.editCategoryMode = true;
        this.showCategoryForm = true;
        await this.service.render();
    }

    public async saveCategory() {
        if (!this.categoryForm.name) return;
        let res;
        if (this.editCategoryMode) {
            res = await wiz.call("update_category", this.categoryForm);
        } else {
            if (!this.categoryForm.id) {
                this.categoryForm.id = this.categoryForm.name.toLowerCase().replace(/[^a-z0-9]/g, '_');
            }
            res = await wiz.call("create_category", this.categoryForm);
        }
        if (res.code === 200) {
            this.showCategoryForm = false;
            await this.loadCategories();
        }
        await this.service.render();
    }

    public async deleteCategory(id: string) {
        let confirm = await this.service.modal.show({ title: '삭제', message: '카테고리를 삭제하시겠습니까?', action: '삭제', cancel: '취소', status: 'error', actionBtn: 'error' });
        if (!confirm) return;
        let res = await wiz.call("delete_category", { id });
        if (res.code === 200) await this.loadCategories();
        await this.service.render();
    }

    public async loadRegions() {
        let res = await wiz.call("regions");
        if (res.code === 200) this.regions = res.data.rows || [];
    }

    public async openCreateRegion() {
        this.regionForm = { id: '', name: '', lat: 0, lng: 0 };
        this.editRegionMode = false;
        this.showRegionForm = true;
        await this.service.render();
    }

    public async openEditRegion(r: any) {
        this.regionForm = { ...r };
        this.editRegionMode = true;
        this.showRegionForm = true;
        await this.service.render();
    }

    public async saveRegion() {
        if (!this.regionForm.name) return;
        let res;
        if (this.editRegionMode) {
            res = await wiz.call("update_region", this.regionForm);
        } else {
            if (!this.regionForm.id) {
                this.regionForm.id = this.regionForm.name.toLowerCase().replace(/[^a-z0-9]/g, '_');
            }
            res = await wiz.call("create_region", this.regionForm);
        }
        if (res.code === 200) {
            this.showRegionForm = false;
            await this.loadRegions();
        }
        await this.service.render();
    }

    public async deleteRegion(id: string) {
        let confirm = await this.service.modal.show({ title: '삭제', message: '지역을 삭제하시겠습니까?', action: '삭제', cancel: '취소', status: 'error', actionBtn: 'error' });
        if (!confirm) return;
        let res = await wiz.call("delete_region", { id });
        if (res.code === 200) await this.loadRegions();
        await this.service.render();
    }

    public async selectRegion(r: any) {
        this.selectedRegionId = r.id;
        await this.service.render();
    }

    public async onRegionMarkerClick(id: string) {
        this.selectedRegionId = id;
        await this.service.render();
    }

    public async loadNaverConfig() {
        let res = await wiz.call("get_naver_config");
        if (res.code === 200) {
            this.naverClientId = res.data.client_id || '';
            this.naverClientSecret = res.data.client_secret || '';
        }
    }

    public async saveNaverConfig() {
        let res = await wiz.call("save_naver_config", {
            client_id: this.naverClientId,
            client_secret: this.naverClientSecret
        });
        if (res.code === 200) {
            await this.service.modal.show({ title: '저장', message: '네이버 API 키가 저장되었습니다.', cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
        }
    }

    public async changePassword() {
        if (!this.currentPassword || !this.newPassword) {
            await this.service.modal.show({ title: '', message: '현재 비밀번호와 새 비밀번호를 입력해주세요.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }
        if (this.newPassword !== this.confirmPassword) {
            await this.service.modal.show({ title: '', message: '새 비밀번호가 일치하지 않습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }
        if (this.newPassword.length < 4) {
            await this.service.modal.show({ title: '', message: '비밀번호는 4자 이상이어야 합니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }

        let res = await wiz.call("change_password", {
            current_password: this.currentPassword,
            new_password: this.newPassword
        });

        if (res.code === 200) {
            await this.service.modal.show({ title: '완료', message: '비밀번호가 변경되었습니다.', cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
            this.currentPassword = '';
            this.newPassword = '';
            this.confirmPassword = '';
        } else {
            await this.service.modal.show({ title: '오류', message: res.data?.message || '비밀번호 변경에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
        await this.service.render();
    }
}
